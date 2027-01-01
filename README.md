# PongClone

A two-paddle game on a tennis court, written in Python with the standard-library `turtle`
module. You can play alone against the computer, play with two people on one keyboard, or
watch the computer play itself.

- **Classic mode:** the paddles move up and down.
- **Advanced mode:** the paddles can also move toward and away from the net, and each side
  picks a swing strength (0.5×, 1× or 2×) that changes how hard it returns the ball.
- **Two AIs:** *Simple* follows the ball. *Predictive* works out where the ball will reach
  its paddle, including bounces off the sidelines.

## Requirements

- [uv](https://docs.astral.sh/uv/). It installs Python 3.14 if you don't have it.
- A Python build with Tk. uv's Python builds and the official python.org installers
  include it.
- Sound is optional: `afplay` (built into macOS) or `mpg123` (Linux).

## Run

```sh
uv run pongclone
```

Three dialogs ask for the number of players (0, 1 or 2), the game mode, and the AI mode.

| Action | Player 1 (left) | Player 2 (right) |
| --- | --- | --- |
| Up / down | `w` / `s` | `↑` / `↓` |
| Left / right (Advanced) | `a` / `d` | `←` / `→` |
| Stronger / weaker swing (Advanced) | `r` / `f` | `o` / `l` |

Press `p` to pause and `q` to quit.

## Development

```sh
uv sync                        # create .venv from uv.lock
uv run pytest                  # game-logic tests; no display needed
uv run ruff check .            # lint
uv run ruff format .           # format
uv run mypy src                # strict type-check
pre-commit install             # run the same checks, and more, on every commit
```

CI (`.github/workflows/ci.yml`) runs lint, type-check, tests, shellcheck and a gitleaks
secret scan on every push and pull request.

The code layout is described in [`architecture.md`](architecture.md). The behaviour
specifications are in [`openspec/specs/`](openspec/specs/).

## Docker

```sh
docker build -t pongclone .
docker run -e DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix --device /dev/snd pongclone
```

The container needs an X11 display from the host.
