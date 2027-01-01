# Proposal

## Why

Colima is now installed, so the Docker image can finally be built and checked locally. There's no single command to do that the same way every time, and the image built from the full `python:3.14-trixie` base is 1.71 GB.

## What Changes

- Add a root `Makefile`:
  - **development:** `sync`, `run`, `lint`, `format`, `typecheck`, `test`, `check`
  - **containers, with `docker buildx`:** `docker-build` (native platform, `--load`), `docker-smoke` (headless check), `docker-buildx-check` (linux/amd64 and linux/arm64, cache only), `docker-run` (needs an X server) and `docker-clean`
- Add a `.dockerignore` allowlist, so only the build inputs reach the build context.
- The Dockerfile moves to `python:3.14-slim-trixie` plus `libtk8.6`, which takes the image from 1.71 GB to 318 MB. It installs the package non-editable and runs `pongclone` directly.
- The image stays local, and nothing is pushed.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `distribution`: the container image's base and install mode change, and a local buildx build requirement is added.

## Impact

- New files: `Makefile` and `.dockerignore`. `Dockerfile` and the `README.md` Docker and Development sections are updated.
- `docker-buildx-check` uses the target name that the claude-meta CI `image-check` job expects. That job stays trimmed for now, because the build is local only.
