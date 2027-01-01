# Tasks

## 1. Build tooling

- [x] 1.1 Add `Makefile` (dev and container targets, compatible with GNU Make 3.81). Check that `make help` lists every target.
- [x] 1.2 Add the `.dockerignore` allowlist. Check that the build context contains only the build inputs.
- [x] 1.3 Move the Dockerfile to slim plus `libtk8.6`, a non-editable install and `CMD ["pongclone"]`. Check that `make docker-build` loads `pongclone:dev` (318 MB, linux/arm64).
- [x] 1.4 Check that `make docker-smoke` prints `ok`, and that `make docker-buildx-check` exits 0 for linux/amd64 and linux/arm64.
- [x] 1.5 Check that 200 frames render under Xvfb inside the image, with the court centred.
- [x] 1.6 Update the README's Development and Docker sections. Check that the `check-doc-set` hook passes.
