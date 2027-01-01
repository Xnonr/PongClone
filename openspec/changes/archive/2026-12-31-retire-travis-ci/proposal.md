# Proposal

## Why

Travis CI hasn't reported a status on recent commits, and its smoke test (`docker run` with no display) couldn't pass anyway. The claude-meta class-M delivery brings a GitHub Actions workflow (`.github/workflows/ci.yml`), so there should be a single CI, and it should be the one that runs.

## What Changes

- **BREAKING:** remove `.travis.yml`. CI no longer builds the Docker image or pushes it to `$DOCKER_NAMESPACE/pongclone`.
- GitHub Actions (`ci.yml`) becomes the project's CI: shellcheck on `bin/`, a gitleaks secret scan, and Python lint, type-check and test jobs that switch on once a `pyproject.toml` exists.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `distribution`: removes the "CI publish" requirement.

## Impact

- `.travis.yml` deleted. Docker Hub images stop updating. An Actions publish job can bring that back as a separate change if it's wanted.
- The `Dockerfile` is unchanged and still builds by hand.
