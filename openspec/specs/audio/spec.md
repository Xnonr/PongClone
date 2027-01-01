# audio Specification

## Purpose
Play sound effects for game events without blocking the game.

## Requirements

### Requirement: Platform playback
The system SHALL play a sound file in the background using `afplay` on macOS (Darwin) and `aplay` on Linux. On Windows it SHALL print "Currently non functional." and play nothing.

#### Scenario: macOS playback
- **WHEN** a sound is triggered on macOS
- **THEN** `afplay <file> &` runs and the game loop continues immediately

### Requirement: Sound assets
Sound files SHALL be found relative to the current working directory. The files `AirPlaneDing.mp3`, `ButtonClickOn.mp3` and `ButtonClickOff.mp3` SHALL be in `src/` next to the game script.

#### Scenario: Run from src
- **WHEN** the game is started with `src/` as the working directory
- **THEN** all three sounds can be found
