# distribution Specification

## Purpose
Package the game as a Docker image and publish it through CI.

## Requirements

### Requirement: Container image
The Dockerfile SHALL build from an official Python 3.14 image that includes Tk, add uv and `mpg123`, install the project with `uv sync --locked --no-dev`, and run `pongclone`.

#### Scenario: Container start
- **WHEN** the image runs with the host X11 socket and sound device passed through
- **THEN** the game window appears on the host display
