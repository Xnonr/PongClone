# audio Specification

## Purpose
Play sound effects for game events without blocking the game.

## Requirements

### Requirement: Platform playback
The system SHALL play a sound file in the background, without blocking the game loop, using `afplay` on macOS (Darwin) and `mpg123 -q` on Linux. When the platform's player isn't installed, or the platform is anything else (such as Windows), the system SHALL play nothing and keep running.

#### Scenario: macOS playback
- **WHEN** a sound is triggered on macOS
- **THEN** `afplay <file>` starts as a background process and the game loop continues immediately

#### Scenario: Player missing
- **WHEN** a sound is triggered on Linux and `mpg123` is not installed
- **THEN** no sound plays and the game continues without an error

### Requirement: Sound assets
The files `AirPlaneDing.mp3`, `ButtonClickOn.mp3` and `ButtonClickOff.mp3` SHALL ship inside the `pongclone` package and be loaded from there, whatever the current working directory.

#### Scenario: Run from another directory
- **WHEN** the game is started from a directory other than the repo root
- **THEN** all three sounds can be found

#### Scenario: Run from src
- **WHEN** the game is started with `src/` as the working directory
- **THEN** all three sounds can be found
