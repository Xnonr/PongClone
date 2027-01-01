# Tasks

## 1. Project scaffolding

- [x] 1.1 Add `pyproject.toml` (uv_build, `pongclone` script, ruff and mypy config, dev group with pytest, ruff 0.17.8 and mypy 2.5.0), `.python-version` (3.14) and `uv.lock`. Check that `uv sync --locked` succeeds.
- [x] 1.2 Remove `requirements.txt`, `src/Pong_Clone.py` and `src/Pong_Clone.ipynb`. Move the MP3s to `src/pongclone/assets/`. Check that `git ls-files src` shows only the package.

## 2. Port the game

- [x] 2.1 Write the pure core (`config`, `model`, `physics`, `ai`, `game`) from the notebook's logic, with the `fix-predictive-ai-target` intercept. Cover it with `tests/`, and check that `uv run pytest` passes.
- [x] 2.2 Write the turtle shell (`render`, `audio`, `app`, `__main__`). Check that `uv run mypy src` reports no errors.
- [x] 2.3 Check that `uv run ruff check .` and `uv run ruff format --check .` exit 0.
- [ ] 2.4 Smoke-test that `uv run pongclone` opens the window, the three dialogs work, and the match plays. This is a manual check. The renderer alone was smoke-tested for 300 Advanced frames without the dialogs.

## 3. Packaging and docs

- [ ] 3.1 Rewrite the `Dockerfile` for Python 3.14 and uv. Check that `docker build .` succeeds on a machine with a working Docker daemon.
- [ ] 3.2 Rewrite `README.md` (install, run, controls, development) and add `architecture.md`. Check that the `check-doc-set` pre-commit hook passes.
- [ ] 3.3 Check that `pre-commit run --all-files` passes and that CI's lint, type-check and test jobs are green on the PR.

## Workflow follow-up

- After merge, archive `fix-predictive-ai-target` and then this change.
