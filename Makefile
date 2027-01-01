# PongClone: development and local container builds.
# `make help` lists the targets. Container targets use docker buildx against the current
# Docker context (Colima locally). Nothing here pushes to a registry.

IMAGE      ?= pongclone
TAG        ?= dev
PLATFORM   ?= linux/$(shell uname -m | sed -e 's/x86_64/amd64/' -e 's/aarch64/arm64/')
PLATFORMS  ?= linux/amd64,linux/arm64
BUILDER    ?=
# X server the container draws on. On macOS with XQuartz: host.docker.internal:0
# (Colima: host.lima.internal:0), after `xhost +localhost`.
DISPLAY_ENV ?= $(DISPLAY)

BUILDX     = docker buildx build $(if $(BUILDER),--builder $(BUILDER))

.DEFAULT_GOAL := help
.PHONY: help sync run lint format typecheck test check \
	docker-build docker-buildx-check docker-smoke docker-run docker-clean

help: ## List the targets
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*## "}; {printf "  %-20s %s\n", $$1, $$2}'

# --- development ------------------------------------------------------------------

sync: ## Create .venv from uv.lock
	uv sync --locked

run: ## Play the game on this machine
	uv run pongclone

lint: ## ruff lint and format check
	uv run ruff check .
	uv run ruff format --check .

format: ## Apply ruff fixes and formatting
	uv run ruff check --fix .
	uv run ruff format .

typecheck: ## mypy --strict on src/
	uv run mypy src

test: ## pytest (no display needed)
	uv run pytest

check: lint typecheck test ## Everything CI runs on Python

# --- containers (local) -------------------------------------------------------------

docker-build: ## Build $(IMAGE):$(TAG) for this machine's platform and load it into Docker
	$(BUILDX) --platform $(PLATFORM) --tag $(IMAGE):$(TAG) --load .

docker-buildx-check: ## Build for every platform in PLATFORMS without keeping the result
	$(BUILDX) --platform $(PLATFORMS) --output type=cacheonly .

docker-smoke: docker-build ## Check the built image headlessly: package, Tk, sounds, mpg123
	docker run --rm $(IMAGE):$(TAG) python -c "\
	import pathlib, shutil, tkinter; \
	from pongclone import audio; \
	missing = [n for n in audio.SOUNDS.values() if not pathlib.Path(audio.sound_path(n)).is_file()]; \
	assert not missing, missing; \
	assert shutil.which('mpg123'), 'mpg123 missing'; \
	print('ok: pongclone importable, Tk', tkinter.TkVersion, '- sounds and mpg123 present')"

docker-run: docker-build ## Play the game from the container (needs an X server on DISPLAY_ENV)
	@test -n "$(DISPLAY_ENV)" || { echo "DISPLAY_ENV is empty: start an X server and set it, e.g. make docker-run DISPLAY_ENV=host.docker.internal:0"; exit 1; }
	docker run --rm -it -e DISPLAY=$(DISPLAY_ENV) $(IMAGE):$(TAG)

docker-clean: ## Remove the local image
	-docker image rm $(IMAGE):$(TAG)
