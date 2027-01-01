# Design

## Context

See proposal.md for why. The specs in `openspec/specs/` describe the notebook's behaviour, and this port must keep it. The delivered CI runs `ruff check .` over the whole repo, `mypy src` and `pytest`. The pre-commit pins are ruff v0.17.8 and mypy v2.5.0.

## Goals / Non-Goals

**Goals:**
- The same gameplay as the notebook, with the fixes listed in the proposal.
- Every rule in the specs lives in pure, typed code that is covered by tests.
- The checks are green locally and in CI with the delivered config, without weakening any hook.

**Non-Goals:**
- A frame-rate cap or a new rendering engine. The spec says the game speed depends on the host machine, and that stays.
- New gameplay features.

## Decisions

### Package is the source; notebook removed
A notebook can't meet `ruff format` or `mypy` as the source of record, and keeping a generated `.py` beside it means CI has to check the two for drift forever.
*Alternative:* keep the notebook as the source (the old `sync-script-with-notebook` plan). Rejected, because it keeps two copies and puts untyped code in `src/`.

### Pure core, thin turtle shell
- `model`: `Ball`, `Paddle`, `Side`, the modes, and the movement limits.
- `physics`: motion, walls, speed limits, hits and angles.
- `ai`: the Simple and Predictive strategies, and the exact intercept prediction.
- `game`: `Game`, which holds the state and has `tick()`; player commands return events.

`render` draws whatever state `Game` gives it, and `app` connects the keys and the loop. Tests import only the core, so CI needs no display.

### Events instead of callbacks in the core
`Game.tick()` and the commands return `Event`s (paddle hit, point scored, strength changed). The shell turns those into sounds and HUD redraws, which keeps the core free of side effects.

### Strict mypy, broad ruff
`mypy --strict` runs over `src`. Ruff selects E, W, F, I, UP, B, SIM, RUF, N, S and PT, with `target-version = "py314"`. The paths claude-meta delivers (`.agents`, `.claude`, `bin`, `plugins`) are excluded, as the delivery asks. `S311` (non-cryptographic random) is ignored, because it's a game.

### Sounds through `importlib.resources`, players through `subprocess`
`subprocess.Popen` with a fixed argument list replaces `os.system(... + '&')`. The player is `afplay` on macOS, or `mpg123 -q` on Linux when it's installed; otherwise nothing plays.

## Risks / Trade-offs

- [Subtle behaviour drift in the port] → The specs' scenarios become tests: paddle limits, the contact angle (-1.8 at 30 below centre), speed limits, scoring, and the AI acting every 26 frames.
- [Players who used the notebook lose their workflow] → Git history keeps it, and `uv run pongclone` is one command.
- [The Docker image is unverified here] → It's noted in the PR, and the CI `image-check` job was trimmed because this repo has no Makefile target for it.
