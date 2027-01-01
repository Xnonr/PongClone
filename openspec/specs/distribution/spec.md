# distribution Specification

## Purpose
Package the game as a Docker image and publish it through CI.

## Requirements

### Requirement: Container image
The Dockerfile SHALL build from the official `python:3.14-slim-trixie` image, add `libtk8.6` and `mpg123` plus uv, install the project with `uv sync --locked --no-dev --no-editable`, and run `pongclone`. The build context SHALL be limited by `.dockerignore` to `pyproject.toml`, `uv.lock`, `.python-version`, `README.md` and `src/`.

#### Scenario: Container start
- **WHEN** the image runs with the host X11 socket and sound device passed through
- **THEN** the game window appears on the host display

### Requirement: Local buildx build
A root `Makefile` SHALL build the image with `docker buildx` against the current Docker context. `make docker-build` SHALL build for the host platform and load `$(IMAGE):$(TAG)` (default `pongclone:dev`). `make docker-buildx-check` SHALL build linux/amd64 and linux/arm64 without keeping an image. No target SHALL push to a registry.

#### Scenario: Native build
- **WHEN** a developer with Colima running runs `make docker-build`
- **THEN** `pongclone:dev` for the host's architecture is available in `docker image ls`

#### Scenario: Both platforms
- **WHEN** a developer runs `make docker-buildx-check`
- **THEN** the build succeeds for linux/amd64 and linux/arm64, and no image is added or pushed

#### Scenario: Headless smoke
- **WHEN** a developer runs `make docker-smoke`
- **THEN** the container confirms that the package imports, Tk loads, and the sounds and `mpg123` are present, without a display
