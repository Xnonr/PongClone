"""`alemax agent dependabot` — Dependabot PRs across the fleet (spec `dependabot-fleet-runner`).

    plan
        List the open Dependabot PRs of every active project, give each one verdict, and write
        `.local/dependabot/<run-id>.json`. Comments on, rebases and merges nothing; reads only
        each checkout's `origin` URL.
    run [--run ID] [--project NAME]... [--dry-run]
        One Ghostty window, a tab per project with PRs in the plan: an interactive session on
        `/alemax:dependabot-merge-all <numbers>`, without `--apply`, so it shows its dry run
        and waits. A project with a live session is not opened again; its prompt is printed.
    run --headless [--accept PROJECT#NUMBER]... [the runner's flags]
        Opt-in: one headless session per project with `ready` or `refresh` PRs. A `failing` or
        `major` PR is an operator decision, and is passed on only when named with `--accept`.

The verdicts, first match wins: `major` (an update crosses a major version, or a version
cannot be read) · `failing` (a red check) · `refresh` (stale, in conflict, or its checks have
not completed) · `ready`. They are a triage, not a merge rule: the one place that decides
whether a PR may merge is the project's own `alemax dependabot` (design, Goals), run by the
project's own session (Guardrail 4). What was merged is read back from GitHub, never taken
from a session's word.

Exit codes: 0 the plan was written, the tabs were opened, or every given PR is merged and no
decision is pending · 3 a PR is still open, a decision is pending, or a project was not
started · 1 not a claude-meta clone, no plan, or an `--accept` the plan does not know.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .. import git
from .. import pins as pins_mod
from ..io import ERROR, FOUND, OK, die
from ..repo import is_meta_repo, toplevel
from . import agent, repin_round
from .collect import active_projects
from .dependabot import is_dependabot

VERDICTS = ("major", "failing", "refresh", "ready")
DECISIONS = ("major", "failing")
PARALLEL = 8
SKILL = "/alemax:dependabot-merge-all"
# GitHub computes mergeability when asked: the first answer for an idle PR is often UNKNOWN.
RECOMPUTE_WAIT = 8
PR_FIELDS = "number,title,body,url,author,mergeable,mergeStateStatus,statusCheckRollup"
RED = ("FAILURE", "CANCELLED", "TIMED_OUT", "STARTUP_FAILURE", "ACTION_REQUIRED", "ERROR")
NOT_RED = ("SUCCESS", "SKIPPED", "NEUTRAL")
# Fewer than a delivery gets (design D7): nothing that edits a file.
TOOLS = ("Read", "Glob", "Grep", "Bash(git *)", "Bash(gh *)", "Bash(uv *)", "Bash(pre-commit *)")
PERMISSION_MODE = "default"
# The flag that arrived with the completed-checks rule (design D8).
NEW_SCRIPT_FLAG = "--checks-timeout"
SCRIPT = ("uv", "run", "--quiet", "--directory", "plugins/alemax", "alemax", "dependabot")

CONTRACT = """\
You are merging Dependabot PRs of this project with no human watching ({env}=1). The operator
has accepted exactly these PRs for squash-merge: {prs}. The confirmation the skill asks for
after its dry run is already given for them. These rules override any step that disagrees.
- Act on no other PR. Edit no file, change no setting, and never ask.
- Run the skill's command once per PR, in that order, one number per Bash call, with --apply
  and a 600000 ms timeout. The script rebases, waits for the checks and runs the hooks itself.
  Never call `gh pr merge` yourself, never pass --allow-no-checks, never use --admin.
- A call that hits the time limit is safe to repeat: run the same command once more.
- When the script prints `stopped:`, leave that PR open, note the reason, and go on to the next
  one. Resolve no conflict and override no check.
- If Dependabot closed a PR and opened another in its place, report both numbers; the new one
  is not accepted.
- When you are resumed, run the command again only for the PRs that are still open.
End your final reply with one line per PR, then the status line, nothing after it:
#<n> merged <sha> | #<n> left open: <why>
done: <the merged numbers> | needs-operator: <each PR left open, and why>
When a PR is open only because its checks had not completed, name it first, like this:
needs-operator: checks pending #<n>; <the other PRs left open, and why>
"""


# --- what a PR updates ----------------------------------------------------------------

UPDATE_LINE = re.compile(r"^Updates `([^`]+)` from (.+?) to (.+?)\s*$", re.M)
TITLE_UPDATE = re.compile(
    r"\b(?:bump|update)\s+(\S+)(?:\s+requirement)?\s+from\s+(.+?)\s+to\s+(.+?)(?:\s+in\s.*)?$",
    re.I,
)
TITLE_COUNT = re.compile(r"\bwith (\d+) updates?\b", re.I)


def updates_in(title: str, body: str) -> list[tuple[str, str, str]] | None:
    """Each update as (name, from, to); None when the PR lists fewer than its title counts."""
    count = TITLE_COUNT.search(title)
    if not count and (m := TITLE_UPDATE.search(title.strip())):
        return [(m[1], m[2], m[3])]
    found = list(dict.fromkeys(UPDATE_LINE.findall((body or "").replace("\r", ""))))
    # Without a count the title names its packages: "bump a, b and c".
    expected = int(count[1]) if count else 1 + len(re.findall(r",| and ", title))
    return found if found and len(found) >= expected else None


def leading_number(version: str) -> int | None:
    """The first number of a version, or of a range's lower bound; None when there is none.

    Only that number: the rest of a version in a PR body is not reliable (design D5).
    """
    bounds = [p.strip() for p in version.strip().strip("`").split(",")]
    lower = [p for p in bounds if not p.startswith(("<", "!="))]
    if not lower:
        return None
    m = re.match(r"(?:>=|~=|===?|>|\^|~|=)?\s*v?(\d+)(?=$|[.\-+_*])", lower[0])
    return int(m[1]) if m else None


def major_updates(title: str, body: str) -> tuple[list[str], str]:
    """(each update that crosses a major version, why the versions cannot be judged)."""
    found = updates_in(title, body)
    if found is None:
        return [], "versions not readable"
    majors, unread = [], []
    for name, old, new in found:
        a, b = leading_number(old), leading_number(new)
        short = name.rstrip("/").rsplit("/", 1)[-1] if "://" in name else name
        if a is None or b is None:
            unread.append(short)
        elif a != b:
            majors.append(f"{short} {old} → {new}")
    return majors, f"versions not readable: {', '.join(unread)}" if unread else ""


# --- one verdict per PR ---------------------------------------------------------------


def latest_checks(rollup: list[dict[str, Any]]) -> list[tuple[str, str]]:
    """(name, conclusion) per check, the newest attempt only; "" while it has not completed."""
    newest: dict[tuple[str, str], dict[str, Any]] = {}
    for c in sorted(rollup or [], key=lambda c: c.get("startedAt") or ""):
        newest[(c.get("workflowName") or "", c.get("name") or c.get("context") or "?")] = c
    out = []
    for (_, name), c in newest.items():
        said = (c.get("conclusion") or c.get("state") or "").upper()
        out.append((name, said if said in RED + NOT_RED else ""))
    return out


def judge(pr: dict[str, Any]) -> dict[str, Any]:
    """The plan's row for one PR, with the first verdict that applies."""
    checks = latest_checks(pr.get("statusCheckRollup") or [])
    red = [name for name, said in checks if said in RED]
    majors, unread = major_updates(pr["title"], pr.get("body") or "")
    mss = pr.get("mergeStateStatus") or "UNKNOWN"
    reasons = [*majors, *([unread] if unread else [])]
    if red:
        reasons.append(f"red: {', '.join(red)}")
    if majors or unread:
        verdict = "major"
    elif red:
        verdict = "failing"
    elif pr.get("mergeable") != "MERGEABLE" or mss in ("UNKNOWN", "DIRTY", "BEHIND"):
        verdict = "refresh"
        reasons.append(f"GitHub says {mss}/{pr.get('mergeable')}")
    elif not checks or any(not said for _, said in checks):
        verdict = "refresh"
        reasons.append("its checks have not completed" if checks else "no checks on its head")
    else:
        verdict = "ready"
    return {
        "number": pr["number"],
        "title": pr["title"],
        "url": pr.get("url", ""),
        "verdict": verdict,
        "reason": "; ".join(reasons),
    }


# --- reading the fleet ----------------------------------------------------------------


def gh_json(*args: str) -> tuple[Any, str]:
    """(the parsed answer, "") or (None, the error): a failure is never an empty list."""
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True, check=False)
    except OSError as exc:
        return None, f"gh: {exc}"
    if done.returncode != 0:
        return None, (done.stderr.strip() or f"gh exited {done.returncode}").splitlines()[0][:300]
    try:
        return json.loads(done.stdout), ""
    except ValueError:
        return None, "gh gave no JSON"


def read_project(p: dict[str, Any]) -> dict[str, Any]:
    """One project's open Dependabot PRs, from its `origin` on GitHub."""
    out: dict[str, Any] = {"name": p["name"], "path": p.get("path", "")}
    if not out["path"] or not Path(out["path"]).is_dir():
        return {**out, "error": f"{out['path'] or 'its folder'} is not here"}
    repo = pins_mod.repo_of(git.probe(out["path"], "remote", "get-url", "origin") or "")
    if not repo:
        return {**out, "error": "no origin remote"}
    out["repo"] = repo
    query = ("pr", "list", "--repo", repo, "--author", "app/dependabot", "--state", "open",
             "--limit", "500", "--json", PR_FIELDS)  # fmt: skip
    rows, error = gh_json(*query)
    if not error and any(r.get("mergeable") == "UNKNOWN" for r in rows):
        time.sleep(RECOMPUTE_WAIT)
        rows, error = gh_json(*query)
    if error:
        return {**out, "error": error}
    out["prs"] = [judge(r) for r in sorted(rows, key=lambda r: r["number"]) if is_dependabot(r)]
    return out


def build_plan(projects: list[dict[str, Any]], run_id: str, here: str | None) -> dict[str, Any]:
    mine: list[dict[str, Any]] = []
    elsewhere: list[dict[str, Any]] = []
    for p in projects:
        other = agent.volume_of(p.get("path", "")) if here else None
        (elsewhere if other not in (None, here) else mine).append(p)
    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        read = list(pool.map(read_project, mine))
    return {
        "run": run_id,
        "kind": "dependabot",
        "projects": [r for r in read if r.get("prs")],
        "clear": [r["name"] for r in read if r.get("prs") == []],
        "unreadable": [{"name": r["name"], "error": r["error"]} for r in read if "error" in r],
        "elsewhere": [p["name"] for p in elsewhere],
    }


def plan_table(plan: dict[str, Any]) -> str:
    prs = [pr for p in plan["projects"] for pr in p["prs"]]
    rows = [
        f"dependabot plan {plan['run']} — {len(prs)} open PR(s) in {len(plan['projects'])} project(s)"
    ]
    for p in plan["projects"]:
        rows.append(f"{p['name']} ({p['repo']})")
        for pr in p["prs"]:
            why = f" — {pr['reason']}" if pr["reason"] else ""
            rows.append(f"  {pr['verdict']:<8} #{pr['number']:<5} {pr['title']}{why}")
    rows += [f"unreadable {u['name']}: {u['error']}" for u in plan["unreadable"]]
    if plan["elsewhere"]:
        rows.append(f"on another volume, not handled here: {', '.join(plan['elsewhere'])}")
    counts = {v: sum(pr["verdict"] == v for pr in prs) for v in VERDICTS}
    counts["clear project(s)"] = len(plan["clear"])
    rows.append(" · ".join(f"{k} {n}" for k, n in counts.items() if n))
    return "\n".join(rows)


def runs_dir(root: Path) -> Path:
    return Path(os.environ.get("DEPENDABOT_RUNS_DIR") or root / ".local" / "dependabot")


def fleet_root() -> tuple[Path, list[dict[str, Any]]]:
    """This clone and its active projects; refuses anywhere but a claude-meta clone."""
    root = toplevel()
    if not is_meta_repo(root):
        die("agent dependabot runs in this volume's claude-meta clone, not in a project")
    projects = active_projects(root)
    if not projects:
        print("projects.yaml has no active project here: nothing to do")
    return root, projects


def cmd_plan(a: argparse.Namespace) -> int:
    root, projects = fleet_root()
    if not projects:
        return OK
    run_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-dependabot"
    plan = build_plan(projects, run_id, agent.volume_of(str(root)))
    record = runs_dir(root) / f"{run_id}.json"
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print(plan_table(plan))
    print(f"record: {record}")
    if plan["projects"]:
        print("next: alemax agent dependabot run   (a tab per project; --headless: unattended)")
    return OK


# --- the runs -------------------------------------------------------------------------


def load_plan(root: Path, run_id: str | None) -> dict[str, Any]:
    base = runs_dir(root)
    records = [base / f"{run_id}.json"] if run_id else sorted(base.glob("*.json"))[-1:]
    if not records or not records[0].is_file():
        what = f"no plan {run_id} in {base}" if run_id else f"no plan in {base}"
        die(f"{what} — run `alemax agent dependabot plan` first", code=ERROR)
    plan = json.loads(records[0].read_text(encoding="utf-8"))
    plan["_path"] = str(records[0])
    return plan


def chosen(plan: dict[str, Any], names: list[str]) -> list[dict[str, Any]]:
    """The plan's projects, narrowed to --project; an unknown name stops the run."""
    known = {p["name"] for p in plan["projects"]}
    if unknown := [n for n in names if n not in known]:
        die(f"not in plan {plan['run']} with open PRs: {', '.join(unknown)}", code=ERROR)
    return [p for p in plan["projects"] if not names or p["name"] in names]


def accepted_prs(projects: list[dict[str, Any]], given: list[str]) -> set[tuple[str, int]]:
    """--accept PROJECT#NUMBER, each one a PR this run knows (design D6)."""
    known = {(p["name"], pr["number"]) for p in projects for pr in p["prs"]}
    out = set()
    for text in given:
        name, _, number = text.rpartition("#")
        key = (name, int(number) if number.isdigit() else 0)
        if key not in known:
            die(f"--accept {text}: no such PR in this run; write it as project#number", code=ERROR)
        out.add(key)
    return out


def script_is_new(p: dict[str, Any]) -> bool:
    """Does the project's own installed script have the completed-checks rule (design D8)?"""
    env = {k: v for k, v in os.environ.items() if k not in agent.RUNNER_ONLY_ENV}
    try:
        done = subprocess.run(
            [*SCRIPT, "--help"], cwd=p["path"], env=env, capture_output=True, text=True, check=False
        )
    except OSError:
        return False
    return done.returncode == 0 and NEW_SCRIPT_FLAG in done.stdout


def live_accounts() -> dict[str, str]:
    """folder → account of every live session on this Mac that registered its presence.

    Presence is optional: where it is not set up, no session is known to be live.
    """
    return {
        os.path.realpath(r["folder"]): r["account"]
        for r in repin_round.live_rows()
        if r.get("folder")
    }


def prompt_for(numbers: list[int], *flags: str) -> str:
    return " ".join([SKILL, *map(str, numbers), *flags])


def cmd_run(a: argparse.Namespace) -> int:
    root, projects = fleet_root()
    if not projects:
        return OK
    if a.accept and not a.headless:
        die("--accept belongs to --headless; in a tab you decide for yourself", code=ERROR)
    plan = load_plan(root, a.run)
    claude = a.claude or os.environ.get("ALEMAX_CLAUDE") or "claude"
    targets: list[dict[str, Any]] = []
    gone: list[dict[str, Any]] = []
    for p in chosen(plan, a.project):
        missing = not Path(p["path"]).is_dir()
        (gone if missing else targets).append(p)
    absent = [f"{p['name']} — {p['path']} is not here" for p in gone]
    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        is_new = dict(
            zip([p["name"] for p in targets], pool.map(script_is_new, targets), strict=True)
        )
    if a.headless:
        return run_headless(root, plan, targets, absent, is_new, claude, a)
    return run_tabs(root, plan, targets, absent, is_new, claude, a)


def run_tabs(
    root: Path,
    plan: dict[str, Any],
    targets: list[dict[str, Any]],
    absent: list[str],
    is_new: dict[str, bool],
    claude: str,
    a: argparse.Namespace,
) -> int:
    live = live_accounts()
    print(f"dependabot {plan['run']}: {len(targets)} project(s) ({plan['_path']})")
    to_open = []
    for p in targets:
        prompt = prompt_for([pr["number"] for pr in p["prs"]])
        account = live.get(os.path.realpath(p["path"]))
        if account:
            print(f"  live already: {p['name']} (@{account}) — paste there: {prompt}")
        else:
            print(f"  {'would open' if a.dry_run else 'opening'} {p['path']}: {prompt}")
            to_open.append((p, prompt))
        for pr in p["prs"]:
            if pr["verdict"] in DECISIONS:
                print(f"    your decision: #{pr['number']} {pr['verdict']} — {pr['reason']}")
        if not is_new[p["name"]]:
            print("    warning: its script may merge before the checks have registered")
    for s in absent:
        print(f"  not opened: {s}")
    if a.dry_run or not to_open:
        return OK
    out_dir = runs_dir(root) / plan["run"]
    out_dir.mkdir(parents=True, exist_ok=True)
    launchers = []
    for p, prompt in to_open:
        f = out_dir / f"tab-{p['name']}.sh"
        body = agent.launcher_script(
            f"alemax agent dependabot — {p['name']}", p["path"], shlex.join([claude, prompt])
        )
        f.write_text(body, encoding="utf-8")
        f.chmod(0o755)
        launchers.append(str(f))
    agent.open_in_ghostty([p for p, _ in to_open], launchers)
    print(f"opened {len(to_open)} tab(s); each shows its dry run and waits for you")
    return OK


def run_headless(
    root: Path,
    plan: dict[str, Any],
    targets: list[dict[str, Any]],
    absent: list[str],
    is_new: dict[str, bool],
    claude: str,
    a: argparse.Namespace,
) -> int:
    accepted = accepted_prs(targets, a.accept)
    held = [f"{s}" for s in absent]
    given: list[dict[str, Any]] = []
    for p in targets:
        numbers = []
        for pr in p["prs"]:
            if pr["verdict"] in DECISIONS and (p["name"], pr["number"]) not in accepted:
                held.append(
                    f"{p['name']} #{pr['number']} — {pr['verdict']}, an operator decision: {pr['reason']}"
                )
            else:
                numbers.append(pr["number"])
        if numbers and not is_new[p["name"]]:
            held.append(
                f"{p['name']} — its merge script predates the completed-checks rule; it needs a "
                "class-M delivery first (/alemax:update-skills, then /alemax:complete-update there)"
            )
        elif numbers:
            given.append({**p, "numbers": numbers})
    cmds = {
        p["name"]: agent.claude_command(
            claude,
            a.max_turns,
            prompt=prompt_for(p["numbers"], "--apply"),
            system=CONTRACT.format(
                env=agent.AUTONOMOUS_ENV, prs=", ".join(f"#{n}" for n in p["numbers"])
            ),
            tools=TOOLS,
            permission_mode=PERMISSION_MODE,
        )
        for p in given
    }
    print(f"dependabot {plan['run']}: {len(given)} project(s) to start ({plan['_path']})")
    if a.dry_run:
        for p in given:
            shown = [*cmds[p["name"]][:-1], "<the contract>"]
            print(f"  would run in {p['path']}: {agent.AUTONOMOUS_ENV}=1 {shlex.join(shown)}")
        for s in held:
            print(f"  would not start: {s}")
        return OK
    if not given:
        for s in held:
            print(f"  not started: {s}")
        print("nothing to start")
        return FOUND if held else OK

    out_dir = runs_dir(root) / plan["run"]
    results = agent.execute(given, lambda p: cmds[p["name"]], a, out_dir)
    results = agent.rewatch(given, results, lambda p: cmds[p["name"]], a, out_dir)
    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        outcomes = list(pool.map(outcome, given))
    for r, o in zip(results, outcomes, strict=True):
        # A resumed tab keeps this run's tools, not a delivery's (design D7).
        r.update(o, tools=list(TOOLS), permission_mode=PERMISSION_MODE)
        (out_dir / f"{r['project']}.json").write_text(json.dumps(r, indent=2) + "\n")
    text = agent.summary(plan, results, held, kind="dependabot") + "\n" + outcome_table(results)
    agent.finish(root, text, results, out_dir, claude, a)
    merged = all(pr["state"] == "MERGED" for r in results for pr in r["prs"])
    asked = any(r["status"] == "needs-operator" for r in results)
    return OK if merged and not asked and not held else FOUND


# --- what GitHub says afterwards ------------------------------------------------------


def outcome(p: dict[str, Any]) -> dict[str, Any]:
    """Each given PR's state and, after a merge, the checks on the default branch."""
    prs = []
    for n in p["numbers"]:
        got, error = gh_json(
            "pr", "view", str(n), "--repo", p["repo"], "--json", "state,mergeCommit"
        )
        sha = (((got or {}).get("mergeCommit")) or {}).get("oid") or ""
        prs.append(
            {"number": n, "state": (got or {}).get("state") or f"unread ({error})", "sha": sha}
        )
    merged = any(pr["state"] == "MERGED" for pr in prs)
    return {"prs": prs, "main": main_checks(p["repo"]) if merged else ""}


def main_checks(repo: str) -> str:
    got, error = gh_json("api", f"repos/{repo}/commits/HEAD/check-runs?per_page=100")
    if error:
        return f"unread ({error})"
    runs = got.get("check_runs") or []
    if not runs:
        return "no checks yet"
    red = [r["name"] for r in runs if (r.get("conclusion") or "").upper() in RED]
    if red:
        return f"failed: {', '.join(red)}"
    return "still running" if any(r.get("status") != "completed" for r in runs) else "passed"


def outcome_table(results: list[dict[str, Any]]) -> str:
    prs = [pr for r in results for pr in r["prs"]]
    merged = sum(pr["state"] == "MERGED" for pr in prs)
    rows = [f"on GitHub: {merged} of {len(prs)} given PR(s) merged"]
    for r in results:
        states = ", ".join(
            f"#{pr['number']} {pr['state'].lower()}{' ' + pr['sha'][:7] if pr['sha'] else ''}"
            for pr in r["prs"]
        )
        main = f" · checks on main: {r['main']}" if r["main"] else ""
        rows.append(f"  {r['project']:<40} {states}{main}")
    return "\n".join(rows)


# --- registration ---------------------------------------------------------------------


def register(subs: Any) -> None:
    d = subs.add_parser("dependabot", help="open Dependabot PRs across the fleet: plan and run")
    dsubs = d.add_subparsers(dest="dependabot_cmd", required=True, metavar="ACTION")
    p = dsubs.add_parser("plan", help="list every open Dependabot PR with a verdict")
    p.set_defaults(func=cmd_plan)
    run = dsubs.add_parser(
        "run", help="a tab per project; with --headless, one unattended session per project"
    )
    run.add_argument("--headless", action="store_true", help="unattended sessions (opt-in)")
    run.add_argument("--run", help="the plan id (default: the newest plan)")
    run.add_argument(
        "--project",
        action="append",
        default=[],
        metavar="NAME",
        help="only this project; repeatable",
    )
    run.add_argument(
        "--accept",
        action="append",
        default=[],
        metavar="PROJECT#NUMBER",
        help="with --headless: also merge this major or failing PR; repeatable",
    )
    run.add_argument("--dry-run", action="store_true", help="print what would start; start nothing")
    agent.add_runner_flags(run, max_turns=120, timeout=90)
    run.set_defaults(func=cmd_run)
