"""dependabot_merge.py — the deterministic half of `/alemax:dependabot-merge` and `…-merge-all`
(spec `alemax-dependabot-skills`).

    dependabot_merge.py <pr> [<pr> …] [--apply]     one or more Dependabot PRs, in order
    dependabot_merge.py --all [--apply]             every open Dependabot PR, oldest first
    dependabot_merge.py --checks-only <pr>          only the red-check verdicts (any PR)

Dry-run by default: prints what it would do and acts on nothing. `--apply` posts the
`@dependabot rebase` comment, polls, and squash-merges (`gh pr merge --squash --delete-branch`).

Per PR: refuses a non-Dependabot author (the whole batch, before acting); skips a closed PR;
on `UNKNOWN`, `DIRTY` or `BEHIND` posts `@dependabot rebase` once and polls every `--interval`
seconds up to `--timeout` (GitHub stops recomputing mergeability after about a week — the
rebase makes it recompute); stops on a conflict that survives the rebase, on `BLOCKED`, or on
a red check. Merging one PR flips the next one touching the same file to `DIRTY` (context
drift), which is why a batch simply runs the same loop per PR, in order, and stops at the
first stop — or goes on to the next PR with `--keep-going`.

**`CLEAN` is not enough to merge.** Where a repo has no required checks, GitHub reports `CLEAN`
for a head whose checks have not registered yet. So a merge needs a workflow run recorded for
the PR's current head SHA, every such run completed, and no check red, waiting up to
`--checks-timeout`. Runs, not the list of checks: a job that starts after another is missing
from the list until then, while its run stays in progress. `--allow-no-checks` is for a repo
with no CI. The merge names the SHA it judged, so a push in between is refused by GitHub.

**A change to `.pre-commit-config.yaml` is tried before it is merged,** because CI does not run
the hooks: every hook runs on the head in a throwaway worktree, and a hook that fails there
and not on the base branch stops the PR.

**A red check is a code failure only after the run executed** (CLAUDE.md ledger entry 6):
before any red check is reported, the script finds the workflow run for the PR's head SHA
(`gh run list`, `gh run view --json jobs`) and says whether a step actually ran. No run, or a
run in which no job completed a single step, is reported as *never executed — an exhausted
Actions pool or disabled workflows, not a code defect; wait for the reset*. Only a run with
a step that ran and failed is reported as a code failure to diagnose.

Output: one line per state change, then per PR `merged <sha>` / `would merge` /
`stopped: <reason>` / `skipped: <reason>`, and a batch summary. Exit 0 when nothing stopped,
1 on a stop or a refusal, 2 on usage or preflight. Needs `gh` (authenticated) and `git`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from .. import pins
from ..io import die

DEPENDABOT_LOGINS = {"app/dependabot", "dependabot[bot]", "dependabot"}
REBASE_STATES = {"UNKNOWN", "DIRTY", "BEHIND"}
PR_FIELDS = (
    "number,title,author,state,isDraft,mergeStateStatus,mergeable,headRefName,headRefOid,url,"
    "baseRefName,files,mergeCommit"
)
HOOKS_CONFIG = ".pre-commit-config.yaml"
NOT_RED = ("success", "skipped", "neutral")
# With --allow-no-checks a run may still be about to register; give it this long to appear.
NO_CHECKS_GRACE = 60


class Gh:
    def __init__(self, repo: str | None) -> None:
        self.repo = repo

    def run(self, *args: str, check: bool = True) -> tuple[int, str, str]:
        cmd = ["gh", *args]
        if self.repo and args and args[0] in ("pr", "run"):
            cmd += ["--repo", self.repo]
        try:
            done = subprocess.run(cmd, capture_output=True, text=True)
        except OSError as exc:
            die(f"cannot run gh: {exc}")
        if check and done.returncode != 0:
            die(f"`{' '.join(cmd)}` failed: {done.stderr.strip() or done.stdout.strip()}", 1)
        return done.returncode, done.stdout, done.stderr

    def json(self, *args: str, check: bool = True):
        _, out, _ = self.run(*args, check=check)
        try:
            return json.loads(out or "null")
        except ValueError:
            die(f"unparseable JSON from gh {' '.join(args[:3])}", 1)


def preflight(gh: Gh) -> None:
    rc, _, err = gh.run("auth", "status", check=False)
    if rc != 0:
        die(f"gh is not authenticated: {err.strip()}")
    if gh.repo is None:
        try:
            subprocess.run(
                ["git", "remote", "get-url", "origin"],
                check=True,
                capture_output=True,
                text=True,
                cwd=str(Path.cwd()),
            )
        except OSError, subprocess.CalledProcessError:
            die("no git remote `origin` here — pass --repo OWNER/REPO")


def pr_view(gh: Gh, n: int) -> dict:
    return gh.json("pr", "view", str(n), "--json", PR_FIELDS)


def is_dependabot(info: dict) -> bool:
    login = (info.get("author") or {}).get("login", "")
    return login in DEPENDABOT_LOGINS or login.startswith("dependabot")


# --- the run-executed verdict (ledger entry 6) --------------------------------


def check_verdicts(gh: Gh, n: int, info: dict) -> tuple[list[str], bool]:
    """Return (lines, any_pending). Each red check gets a verdict: never executed vs executed."""
    lines: list[str] = []
    checks = (
        gh.json("pr", "checks", str(n), "--json", "name,state,bucket,link,workflow", check=False)
        or []
    )
    pending = any(c.get("bucket") == "pending" for c in checks)
    red = [c for c in checks if c.get("bucket") in ("fail", "cancel")]
    if not checks:
        lines.append(f"#{n}: no checks reported for this PR")
        return lines, False
    if not red:
        lines.append(
            f"#{n}: checks — {len(checks)} reported, none red"
            + (", some pending" if pending else "")
        )
        return lines, pending
    sha = info.get("headRefOid", "")
    runs = (
        gh.json(
            "run",
            "list",
            "--branch",
            info.get("headRefName", ""),
            "--limit",
            "30",
            "--json",
            "databaseId,status,conclusion,workflowName,headSha",
            check=False,
        )
        or []
    )
    runs = [r for r in runs if r.get("headSha") == sha]
    if not runs:
        lines.append(
            f"#{n}: {len(red)} red check(s) but NO workflow run recorded for {sha[:7]} — Actions never started "
            "(exhausted pool or disabled workflows), not a code defect; wait for the monthly reset (CLAUDE.md ledger 7)"
        )
        return lines, pending
    for r in runs:
        rid = r.get("databaseId")
        detail = (
            gh.json("run", "view", str(rid), "--json", "status,conclusion,jobs", check=False) or {}
        )
        jobs = detail.get("jobs") or []
        executed_step = None
        for job in jobs:
            for step in job.get("steps") or []:
                if step.get("status") == "completed" and step.get("conclusion") in (
                    "success",
                    "failure",
                ):
                    executed_step = (job.get("name"), step.get("name"))
                    break
            if executed_step:
                break
        failed_at = None
        for job in jobs:
            if job.get("conclusion") == "failure":
                for step in job.get("steps") or []:
                    if step.get("conclusion") == "failure":
                        failed_at = (job.get("name"), step.get("name"))
                        break
                if failed_at:
                    break
        label = f"run {rid} ({r.get('workflowName')}, {r.get('status')}/{r.get('conclusion')})"
        if r.get("status") != "completed":
            lines.append(f"#{n}: {label}: still running — not a verdict yet")
        elif executed_step is None:
            lines.append(
                f"#{n}: {label}: NEVER EXECUTED — no job completed a single step; an exhausted Actions pool or "
                "disabled workflows, not a code defect; wait for the reset, do not touch the code (CLAUDE.md ledger 7)"
            )
        elif failed_at:
            lines.append(
                f'#{n}: {label}: executed — job "{failed_at[0]}" failed at step "{failed_at[1]}"; a code failure to diagnose'
            )
        elif r.get("conclusion") == "success":
            lines.append(f"#{n}: {label}: executed and green")
        else:
            lines.append(
                f"#{n}: {label}: executed, conclusion {r.get('conclusion')} — read the run"
            )
    return lines, pending


# --- may this head be merged? ---------------------------------------------------


def head_status(gh: Gh, n: int, info: dict) -> str:
    """The checks on the PR's current head: "red", "none", "pending" or "green"."""
    checks = (
        gh.json("pr", "checks", str(n), "--json", "name,state,bucket,link,workflow", check=False)
        or []
    )
    if any(c.get("bucket") in ("fail", "cancel") for c in checks):
        return "red"
    sha = info.get("headRefOid", "")
    fields = "databaseId,status,conclusion,workflowName,event,headSha"
    listed = gh.json("run", "list", "--commit", sha, "--limit", "50", "--json", fields, check=False)
    newest: dict[tuple, dict] = {}  # gh lists newest first; a re-run replaces the older one
    for r in listed or []:
        if r.get("headSha") == sha:
            newest.setdefault((r.get("workflowName"), r.get("event")), r)
    if not newest:
        return "none"
    if any(r.get("status") != "completed" for r in newest.values()):
        return "pending"
    if any(r.get("conclusion") not in NOT_RED for r in newest.values()):
        return "red"  # a run that failed before it could report a check
    return "pending" if any(c.get("bucket") == "pending" for c in checks) else "green"


class HooksError(Exception):
    """The hooks could not be run, so nothing is known about them."""


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if done.returncode != 0:
        raise HooksError(f"git {args[0]} failed: {(done.stderr or done.stdout).strip()[-200:]}")
    return done.stdout.strip()


def _hooks_env() -> dict[str, str]:
    """The caller's environment, without this package's venv and without skipped hooks."""
    env = {k: v for k, v in os.environ.items() if k not in ("VIRTUAL_ENV", "SKIP")}
    if venv := os.environ.get("VIRTUAL_ENV"):
        own = str(Path(venv) / "bin")
        env["PATH"] = os.pathsep.join(
            d for d in env.get("PATH", "").split(os.pathsep) if d.rstrip("/") != own
        )
    return env


def failed_hooks(output: str) -> list[str]:
    """The ids of the failed hooks: `name....Failed`, then `- hook id: <id>`."""
    failed, last = [], ""
    for line in output.splitlines():
        if line.startswith("- hook id: "):
            if last == "Failed":
                failed.append(line.removeprefix("- hook id: ").strip())
            last = ""
        elif m := re.search(r"\.{3,}.*?(Passed|Failed|Skipped)$", line.rstrip()):
            last = m[1]
    return failed


def run_hooks(clone: Path, sha: str, tmp: Path) -> tuple[list[str], bool]:
    """(failed hook ids, whether the config stops at the first failure) for one commit."""
    tree = tmp / sha[:12]
    env = _hooks_env()
    _git(
        clone, "-c", "core.hooksPath=/dev/null", "worktree", "add", "-q", "--detach", str(tree), sha
    )
    try:
        if not (tree / HOOKS_CONFIG).is_file():
            return [], False
        tool = shutil.which("pre-commit", path=env.get("PATH"))
        if not tool:
            raise HooksError("pre-commit is not installed")
        done = subprocess.run(
            [tool, "run", "--all-files", "--color", "never"],
            cwd=tree,
            env=env,
            capture_output=True,
            text=True,
        )
        failed = failed_hooks(done.stdout)
        if done.returncode != 0 and not failed:
            said = (done.stdout + done.stderr).strip().splitlines() or ["no output"]
            raise HooksError(f"pre-commit exited {done.returncode}: {said[-1][:200]}")
        config = (tree / HOOKS_CONFIG).read_text(encoding="utf-8")
        return failed, bool(re.search(r"^\s*fail_fast:\s*true\b", config, re.M))
    finally:
        subprocess.run(
            ["git", "-C", str(clone), "worktree", "remove", "--force", str(tree)],
            capture_output=True,
        )


def _stopped(_signum: int, _frame: object) -> None:
    raise SystemExit(143)


def hooks_verdict(info: dict) -> str | None:
    """None when the PR's hooks may be merged, else why not (spec alemax-dependabot-skills)."""
    m = re.match(r"https://[^/]+/([^/]+/[^/]+)/pull/(\d+)", info.get("url", ""))
    sha, base = info.get("headRefOid", ""), info.get("baseRefName") or "main"
    tmp = Path(tempfile.mkdtemp(prefix="alemax-hooks-"))
    # A session's tool call that hits its time limit is killed; still remove the worktrees.
    before_term = signal.signal(signal.SIGTERM, _stopped)
    try:
        clone = Path(_git(Path.cwd(), "rev-parse", "--show-toplevel"))
        origin = pins.repo_of(_git(clone, "remote", "get-url", "origin"))
        if not m or (origin or "").lower() != m[1].lower():
            raise HooksError(f"this is not a clone of {m[1] if m else 'the PR repository'}")
        _git(clone, "fetch", "-q", "origin", f"pull/{m[2]}/head")
        print(f"  {HOOKS_CONFIG} changes: running every hook on {sha[:7]} (CI does not)")
        failed, fail_fast = run_hooks(clone, sha, tmp)
        if not failed:
            print("  hooks: all pass")
            return None
        if fail_fast:
            return f"hook {failed[0]} fails on this head, and fail_fast hides the hooks after it"
        _git(clone, "fetch", "-q", "origin", base)
        before, _ = run_hooks(clone, _git(clone, "rev-parse", "FETCH_HEAD"), tmp)
        new = [h for h in failed if h not in before]
        if old := [h for h in failed if h in before]:
            print(f"  hooks already failing on {base} before this PR: {', '.join(old)}")
        if new:
            return f"hook {', '.join(new)} fails on this head and not on {base}"
        return None
    except (HooksError, OSError) as exc:
        return f"the hooks could not be run: {exc}"
    finally:
        signal.signal(signal.SIGTERM, before_term)
        shutil.rmtree(tmp, ignore_errors=True)


# --- one PR ------------------------------------------------------------------


def handle(gh: Gh, n: int, a: argparse.Namespace) -> str:
    """Return 'merged <sha>' | 'would merge' | 'skipped: …' | 'stopped: …'."""
    info = pr_view(gh, n)
    print(f"#{n} {info.get('title', '')}")
    if info.get("state") != "OPEN":
        return f"skipped: {info.get('state', '?').lower()}"
    if info.get("isDraft"):
        return "stopped: draft PR"
    rebased_from: str | None = None  # the head the rebase was asked for
    stale_since: float | None = None
    head, checks_since, hooks_ok = "", 0.0, False

    def wait() -> dict:
        time.sleep(a.interval)
        return pr_view(gh, n)

    while True:
        mss, mrg = info.get("mergeStateStatus"), info.get("mergeable")
        if info.get("state") != "OPEN":
            return f"skipped: {info.get('state', '?').lower()} while waiting"
        if info.get("headRefOid", "") != head:  # a new head: nothing known about it carries over
            head, checks_since, hooks_ok = info.get("headRefOid", ""), time.monotonic(), False
        sha = head[:7]
        print(f"  state: mergeStateStatus={mss} mergeable={mrg} head={sha}")
        if mss in ("DRAFT", "HAS_HOOKS"):
            return (
                "stopped: draft PR"
                if mss == "DRAFT"
                else "stopped: HAS_HOOKS — a pre-receive hook gates the merge"
            )
        if mss in REBASE_STATES or mrg != "MERGEABLE":
            stale_since = time.monotonic() if stale_since is None else stale_since
            if rebased_from is None:
                if not a.apply:
                    return f"would post `@dependabot rebase` (state {mss}/{mrg}) and poll up to {a.timeout}s — re-run with --apply"
                gh.run("pr", "comment", str(n), "--body", "@dependabot rebase")
                print("  posted `@dependabot rebase`")
                rebased_from = head
            elif mrg == "CONFLICTING" and head != rebased_from:
                return "stopped: conflict survives the rebase — resolve it by hand"
            if time.monotonic() - stale_since >= a.timeout:
                if mrg == "CONFLICTING":
                    return f"stopped: conflict survives the rebase request — Dependabot pushed nothing in {a.timeout}s; resolve it by hand"
                return f"stopped: still {mss}/{mrg} after {a.timeout}s — the bot may be slow or rate-limited; re-run later"
            info = wait()
            continue
        stale_since = None
        if mss not in ("CLEAN", "BLOCKED", "UNSTABLE"):
            return f"stopped: unexpected state {mss}/{mrg}"

        # Mergeable. Whether it may be merged depends on the runs on this very head.
        status = head_status(gh, n, info)
        waited = time.monotonic() - checks_since
        if status == "red":
            for ln in check_verdicts(gh, n, info)[0]:
                print("  " + ln)
            return f"stopped: {mss.lower()} — see the verdict lines above; the script never merges past a red check"
        if status == "pending":
            if not a.apply:
                return f"stopped: checks pending on {sha} (dry-run does not wait)"
            if waited >= a.checks_timeout:
                return f"stopped: checks pending on {sha} after {a.checks_timeout}s — re-run to go on waiting"
            print(f"  checks pending — polling again in {a.interval}s")
            info = wait()
            continue
        if status == "none":
            limit = (
                min(NO_CHECKS_GRACE, a.checks_timeout) if a.allow_no_checks else a.checks_timeout
            )
            if not a.apply:
                if not a.allow_no_checks:
                    return f"stopped: no workflow run for {sha} yet (dry-run does not wait)"
            elif waited < limit:
                print(f"  no workflow run for {sha} yet — polling again in {a.interval}s")
                info = wait()
                continue
            elif not a.allow_no_checks:
                return f"stopped: no workflow run for {sha} after {a.checks_timeout}s — Actions never started, or the repo has no CI (then: --allow-no-checks)"
        if mss != "CLEAN":
            # Green, yet not CLEAN: GitHub may be a moment behind, or something else blocks it.
            if not a.apply or waited >= a.checks_timeout or mss == "BLOCKED":
                return f"stopped: {mss.lower()} although no check is red — a review or a rule may be missing"
            info = wait()
            continue
        hooks = any(f.get("path") == HOOKS_CONFIG for f in info.get("files") or [])
        if not a.apply:
            first = "run the hooks on this head, then " if hooks else ""
            return f"would {first}merge (squash, delete branch) — re-run with --apply"
        if hooks and not hooks_ok:
            if why := hooks_verdict(info):
                return f"stopped: {why}"
            hooks_ok = True
            info = pr_view(gh, n)  # the hooks took a while: judge the head again
            continue
        rc, _, err = gh.run(
            "pr", "merge", str(n), "--squash", "--delete-branch", "--match-head-commit", head,
            check=False,
        )  # fmt: skip
        merged = pr_view(gh, n)
        if merged.get("state") != "MERGED":
            if merged.get("headRefOid") != head:
                info = merged
                continue
            return f"stopped: the merge was refused: {err.strip()[:200] or f'gh exited {rc}'}"
        return f"merged {((merged.get('mergeCommit') or {}).get('oid') or 'ok')[:7]}"


def cmd_merge(a: argparse.Namespace) -> int:
    if not a.prs and not a.all:
        die("give PR number(s) or --all", 2)
    gh = Gh(a.repo)
    preflight(gh)

    targets = list(a.prs)
    if a.all:
        rows = (
            gh.json(
                "pr",
                "list",
                "--author",
                "app/dependabot",
                "--state",
                "open",
                "--limit",
                "50",
                "--json",
                "number",
            )
            or []
        )
        found = sorted(r["number"] for r in rows)
        if not found:
            print("no open Dependabot PRs")
            return 0
        targets += [n for n in found if n not in targets]
    print(
        ("APPLY" if a.apply else "DRY RUN")
        + f" — {len(targets)} PR(s): "
        + " ".join(f"#{n}" for n in targets)
    )

    if a.checks_only:
        stopped = False
        for n in targets:
            info = pr_view(gh, n)
            lines, _ = check_verdicts(gh, n, info)
            for ln in lines:
                print(ln)
            stopped = stopped or any("NEVER EXECUTED" in ln or "code failure" in ln for ln in lines)
        return 1 if stopped else 0

    # Safety gate on the whole set before acting on any.
    refused = []
    for n in targets:
        info = pr_view(gh, n)
        if not is_dependabot(info):
            refused.append(
                f"#{n} is by {(info.get('author') or {}).get('login', '?')}, not Dependabot"
            )
    if refused:
        for r in refused:
            print("refused: " + r)
        print(
            "stopped: the batch contains a non-Dependabot PR; this script only drives `@dependabot rebase` — merge it by hand"
        )
        return 1

    results: dict[int, str] = {}
    for i, n in enumerate(targets):
        results[n] = handle(gh, n, a)
        print(f"  → {results[n]}")
        if results[n].startswith("stopped") and not a.keep_going:
            for rest in targets[i + 1 :]:
                results[rest] = "untouched: an earlier PR stopped the batch"
            break
    print()
    print("summary:")
    for n, r in results.items():
        print(f"  #{n}: {r}")
    return 1 if any(r.startswith("stopped") for r in results.values()) else 0


def register(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("prs", nargs="*", type=int, help="PR number(s), processed in order")
    ap.add_argument("--all", action="store_true", help="every open Dependabot PR, oldest first")
    ap.add_argument(
        "--apply", action="store_true", help="act (comment, poll, merge); default is a dry run"
    )
    ap.add_argument(
        "--checks-only",
        action="store_true",
        help="print the red-check verdicts for the PR(s) and stop (any author)",
    )
    ap.add_argument(
        "--timeout",
        type=int,
        default=180,
        help="seconds to wait for the bot per PR (default 180)",
    )
    ap.add_argument(
        "--checks-timeout",
        type=int,
        default=480,
        help="seconds to wait for the checks on one head (default 480)",
    )
    ap.add_argument(
        "--allow-no-checks",
        action="store_true",
        help="merge a head with no workflow run: a repo with no CI",
    )
    ap.add_argument(
        "--keep-going",
        action="store_true",
        help="after a stopped PR go on to the next one (default: stop the batch)",
    )
    ap.add_argument(
        "--interval", type=int, default=20, help="poll interval in seconds (default 20)"
    )
    ap.add_argument("--repo", help="OWNER/REPO (default: the current repo's origin)")
    ap.set_defaults(func=cmd_merge)
