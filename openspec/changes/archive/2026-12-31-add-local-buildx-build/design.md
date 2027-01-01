# Design

## Context

Colima 0.10.3 runs Docker 29.5 with the containerd image store, and buildx 0.39.1 has a `colima` builder that covers linux/arm64 natively and linux/amd64 through emulation. macOS ships GNU Make 3.81, and there's no X server (XQuartz) on this machine.

## Goals / Non-Goals

**Goals:**
- One command each to build, check and clean the image locally.
- A smaller image.

**Non-Goals:**
- Pushing to a registry, or publishing from CI.
- Running the game's window from a container on macOS. That needs XQuartz, so it's documented, not automated.

## Decisions

### Slim base plus `libtk8.6`
The slim image already has Python's `_tkinter`, and it only lacks `libtk8.6` and `libtcl8.6`. Installing `libtk8.6` fixes that and cuts 1.71 GB to 318 MB.
*Alternative:* keep the full image. Rejected, because it's five times larger for no benefit.

### The builder comes from the current Docker context
`docker buildx build` runs with no `--builder` by default, so it uses whatever Docker context is active (Colima here). `BUILDER=` overrides it. The containerd store lets a multi-platform `--output type=cacheonly` build run without creating a `docker-container` builder.

### Headless smoke target
`docker-smoke` imports the package and Tk, and checks that the sounds and `mpg123` are present, with no display needed. A one-off Xvfb run confirmed that the renderer draws 200 frames inside the image, with the court centred.

### Make 3.81 compatible
No `.ONESHELL` and no grouped targets. Recipes are plain one-liners.

## Risks / Trade-offs

- [amd64 builds are emulated on Apple silicon, so they're slow] → `docker-build` uses the native platform. Only `docker-buildx-check` builds both.
- [`docker-run` can't be verified here] → It refuses with a clear message when `DISPLAY_ENV` is empty, and the README explains the XQuartz setup.
