# python-project Specification

## Purpose

Defines how PongClone is packaged, run and checked, so that every contributor and CI use the same toolchain.

## Requirements

### Requirement: uv-managed package
The project SHALL be a `src/`-layout package named `pongclone`, declared in `pyproject.toml` with `requires-python = ">=3.14"`. It SHALL have a committed `uv.lock` and `.python-version`. It SHALL have no runtime dependencies beyond the standard library.

#### Scenario: Fresh clone
- **WHEN** a contributor runs `uv sync` in a fresh clone
- **THEN** uv creates the environment from `uv.lock` without needing pip or a requirements file

### Requirement: Console entry point
The package SHALL provide a `pongclone` console script that starts the game, and `python -m pongclone` SHALL start it too.

#### Scenario: Run from anywhere
- **WHEN** a user runs `uv run pongclone` from any directory inside the clone
- **THEN** the game window opens and the sounds are found

### Requirement: Lint and format
All first-party Python SHALL pass `ruff check` and `ruff format --check` with the configuration in `pyproject.toml`. The paths claude-meta delivers (`.agents`, `.claude`, `bin`, `plugins`) SHALL be excluded.

#### Scenario: CI lint
- **WHEN** CI runs `uv run ruff check .` and `uv run ruff format --check .`
- **THEN** both exit 0

### Requirement: Static typing
`src/` SHALL pass `mypy --strict`.

#### Scenario: CI type-check
- **WHEN** CI runs `uv run mypy src`
- **THEN** it reports no errors

### Requirement: Logic tests
The game rules in the specs SHALL be covered by pytest tests that need no display. The rules are paddle movement, ball physics, collisions, swing strength, scoring, AI cadence and prediction.

#### Scenario: CI test
- **WHEN** CI runs `uv run pytest` on a runner without a display
- **THEN** all tests pass
