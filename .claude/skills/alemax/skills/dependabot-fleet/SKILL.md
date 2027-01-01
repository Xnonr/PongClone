---
name: dependabot-fleet
description: "Use when the operator asks about Dependabot PRs across the fleet, or wants them merged in every project. From this volume's claude-meta, `alemax agent dependabot` lists every open Dependabot PR with one verdict (`major`, `failing`, `refresh`, `ready`), naming a major upgrade hidden inside a grouped PR, then opens one Ghostty tab per project on `/alemax:dependabot-merge-all`, where nothing merges until the operator says so. `--headless` is the opt-in unattended run. claude-meta never merges a PR itself."
license: MIT
compatibility: Requires `gh` (authenticated), git, `uv`, Ghostty and the `claude` CLI. Runs from a FORK claude-meta clone on its per-volume branch — it reads that volume's projects.yaml.
argument-hint: "[--project NAME] [--headless [--accept PROJECT#NUMBER]]"
allowed-tools: Bash(uv run --directory plugins/alemax alemax agent dependabot *)
metadata:
  context: claude-meta-only
  author: alemax
  reviewed_model: claude-5
  reviewed: "2026-12-20"
---

## Wraps

`alemax agent dependabot` — `plan` and `run`. Run it from the repo root as
`uv run --directory plugins/alemax alemax agent dependabot <action> …`; `--help` documents every
flag. The verdicts, what a session may do and how the result is read are in spec
`dependabot-fleet-runner`; the rules for one merge are in spec `alemax-dependabot-skills`.

## Steps

1. **Plan:** `uv run --directory plugins/alemax alemax agent dependabot plan`. It changes nothing.
   With no open PR, say so and stop.
2. **Show the table as printed.** Then name every `major` update with its versions, every `failing`
   PR with its red check, and every project it could not read. A major is the operator's to accept,
   one PR at a time.
3. **Ask which run** (AskUserQuestion), naming the projects and the PR counts:
   - **tabs** (the default): one visible session per project. Each shows its dry run and waits.
   - **headless**: `ready` and `refresh` PRs merge with nobody watching. A `major` or `failing` PR
     joins only if the operator names it: `--accept <project>#<number>`.
4. **Start it.**
   - Tabs: `… agent dependabot run [--project NAME]`. For a project that already has a live session,
     give the operator the prompt it prints.
   - Headless: first `… agent dependabot run --headless [--accept …] --dry-run`, then the same line
     without `--dry-run`, in the background: it takes minutes to an hour.
5. **Report.**

## Report

- **Tabs:** which opened, which project was live already, and each PR that needs a decision.
- **Headless:** the `on GitHub:` block, which is what GitHub shows and not what a session claimed:
  merged PRs, PRs still open and why, and the checks on each `main`. Then what was not started. A
  project "needs a class-M delivery first" → `/alemax:update-skills`, then its own
  `/alemax:complete-update`.

## Not for

- **One project's PRs:** `/alemax:dependabot-merge-all` in that project's session.
- **Merging from here** with `gh pr merge`, or editing a project: each merge is made by that
  project's own session (Guardrail 4).
- **Adapting code to a major upgrade:** that is work for the project's session.
