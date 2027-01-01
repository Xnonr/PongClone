# Design

## Context

See proposal.md. The class-M `ci.yml` switches each job on from a `detect` step. PongClone has no `pyproject.toml`, so only shellcheck and gitleaks run for now.

## Goals / Non-Goals

**Goals:**
- One CI system, and it actually runs.

**Non-Goals:**
- Publishing the Docker image from Actions. Deferred until someone needs the image.
- Adding a `pyproject.toml`. Deferred, because it would turn on ruff and mypy against game code that hasn't been linted yet.

## Decisions

### Remove instead of porting the Docker push now
Nothing shows Travis has run recently, so nothing depends on the push. Porting it would need Docker Hub secrets in GitHub, and that's an operator decision.
*Alternative:* add an Actions publish job in the same PR. Rejected, because it would widen the change and needs secrets nobody has set up.

## Risks / Trade-offs

- [Someone pulls `xnonr/pongclone:latest` expecting updates] → The image was already stale, because it ships the old `Pong_Clone.py`. The `sync-script-with-notebook` change is where publishing gets reconsidered.
