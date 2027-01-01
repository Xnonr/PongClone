# Proposal

## Why

The game lives in a Jupyter notebook plus a stale `.py` export, with no `pyproject.toml`, no lockfile, no tests, and a `requirements.txt` that lists `tk` (which isn't a pip package). The CI and pre-commit that came with the claude-meta delivery expect a modern Python project: `uv sync --locked`, `ruff check` and `ruff format --check`, `mypy src` and `pytest`. So today they either skip Python or would fail on it. The code also can't be tested: all its state is in globals and tied to turtle objects.

## What Changes

- Add `pyproject.toml` (uv, with the `uv_build` backend), `uv.lock` and `.python-version`, on Python 3.14 (the claude-meta minimum). Add a `pongclone` console script.
- Port the notebook (the canonical, newest code) into a typed `src/pongclone/` package. The pure game logic (`model`, `physics`, `ai`, `game`) is split from turtle rendering (`render`) and from sound (`audio`).
- Configure ruff (lint and format) and strict mypy, and add pytest tests for the game logic. CI's lint, type-check and test jobs then run for real.
- **BREAKING:** remove `src/Pong_Clone.ipynb`, `src/Pong_Clone.py` and `requirements.txt`; git history keeps them. The package is the only source.
- Move the sound files into the package and load them from there, so the game runs from any directory. On Linux, play them with `mpg123`: `aplay` can't play MP3s.
- The Dockerfile runs the package with uv on Python 3.14.
- This replaces the in-flight change `sync-script-with-notebook`, which is withdrawn: with no notebook there's nothing to sync. It also implements `fix-predictive-ai-target`.

## Capabilities

### New Capabilities

- `python-project`: how the project is built, checked and run (uv, ruff, mypy, pytest, the entry point).

### Modified Capabilities

- `audio`: sounds ship inside the package, and Linux uses `mpg123`.
- `distribution`: the container image runs the package with uv.
- `game-control`: player keys are bound once when the match starts, not every frame.
- `scoring`: corrects the re-serve wording. The ball is served toward the player who scored, which is what the code has always done and what the existing scenario already says.

## Impact

- The `src/` layout changes completely, and `python3 src/Pong_Clone.py` no longer works. The run command is now `uv run pongclone`.
- `README.md` and the `Dockerfile` are rewritten. `architecture.md` is added, since `CLAUDE.md` points to it.
- The Docker image can't be verified on this machine, because the Docker daemon isn't working.
