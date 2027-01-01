---
name: alemax-dependabot-fleet
description: "Use when the user asks about Dependabot PRs across the fleet, or wants them merged in every project. From this volume's claude-meta, `alemax agent dependabot` lists every open Dependabot PR with one verdict (`major`, `failing`, `refresh`, `ready`), naming a major upgrade hidden inside a grouped PR, then opens one Ghostty tab per project on `$alemax-dependabot-merge-all`, where nothing merges until the user says so. `--headless` is the opt-in unattended run. claude-meta never merges a PR itself."
license: MIT
metadata:
  author: alemax
  version: "1.0"
  source_reviewed_model: claude-5
  source_reviewed: "2026-12-20"
---

## Working directory

Keep the working directory at the claude-meta clone's root; every command below runs from it.
`alemax` is the packaged CLI under `plugins/alemax/`. This runs only in a claude-meta clone:
it reads that volume's `projects.yaml`.

## Wraps

`alemax agent dependabot` — `plan` and `run`, run as
`uv run --directory plugins/alemax alemax agent dependabot <action>`; `--help` documents every flag.
Spec `dependabot-fleet-runner` defines the verdicts, what a session may do and how the result is
read; spec `alemax-dependabot-skills` defines the rules for one merge. The sessions it starts are
Claude sessions, one per project.

## Steps

1. **Plan:** `uv run --directory plugins/alemax alemax agent dependabot plan`. It changes nothing.
   With no open PR, say so and stop.
2. **Show the table as printed.** Then name every `major` update with its versions, every `failing`
   PR with its red check, and every project it could not read. A major is the user's to accept, one
   PR at a time.
3. **Ask the user which run,** naming the projects and the PR counts:
   - **tabs** (the default): one visible session per project. Each shows its dry run and waits.
   - **headless**: `ready` and `refresh` PRs merge with nobody watching. A `major` or `failing` PR
     joins only if the user names it: `--accept <project>#<number>`.
4. **Start it.**
   - Tabs: `… agent dependabot run [--project NAME]`. For a project that already has a live session,
     give the user the prompt it prints.
   - Headless: first `… agent dependabot run --headless [--accept …] --dry-run`, then the same line
     without `--dry-run`. It takes minutes to an hour, so do not run it under a short tool timeout.
5. **Report.**

## Report

- **Tabs:** which opened, which project was live already, and each PR that needs a decision.
- **Headless:** the `on GitHub:` block, which is what GitHub shows and not what a session claimed:
  merged PRs, PRs still open and why, and the checks on each `main`. Then what was not started. A
  project "needs a class-M delivery first" → `$alemax-update-skills`, then its own
  `$alemax-complete-update`.

## Not for

- **One project's PRs:** `$alemax-dependabot-merge-all` in that project's session.
- **Merging from here** with `gh pr merge`, or editing a project: each merge is made by that
  project's own session (Guardrail 4).
- **Adapting code to a major upgrade:** that is work for the project's session.
