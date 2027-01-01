# distribution Specification

## Purpose
Package the game as a Docker image and publish it through CI.

## Requirements

### Requirement: Container image
The Dockerfile SHALL build from `ubuntu:latest`, install `python3.9`, `python3-tk`, `alsa-utils` and `mpg123`, copy `src/` into `/code`, and run `python3.9 ./Pong_Clone.py` from there.

#### Scenario: Container start
- **WHEN** the image runs with the host X11 socket and sound device passed through
- **THEN** the game window appears on the host display

### Requirement: CI publish
On each build, Travis CI SHALL build the image, tag it with `0.3`, `latest` and `travis-<build number>`, push it to `$DOCKER_NAMESPACE/pongclone`, and then check that a container started from the image is running.

#### Scenario: Successful pipeline
- **WHEN** a Travis build runs with Docker credentials set
- **THEN** all three tags are pushed to the registry
