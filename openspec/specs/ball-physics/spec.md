# ball-physics Specification

## Purpose
Move the ball every frame and handle wall bounces, serves and speed limits.

## Requirements

### Requirement: Per-frame motion
Each unpaused frame, the system SHALL add the ball's velocity (dx, dy) to its position. The game SHALL NOT cap the frame rate, so the game speed depends on how fast the host machine runs the loop.

#### Scenario: Motion step
- **WHEN** the ball is at (0, 0) with velocity (3, -1.5) and one frame runs
- **THEN** the ball is at (3, -1.5)

### Requirement: Default speed and serve
The default ball speed SHALL be 3.0. A serve SHALL set dx and dy to ±3.0 and then multiply dy by a random value between -1 and 1. The first serve SHALL go toward paddle B (positive dx).

#### Scenario: Opening serve
- **WHEN** a match starts
- **THEN** the ball starts at (0, 0) and moves to the right

### Requirement: Sideline bounce
When the ball's y goes past top - 10 (290) or below bottom + 10 (-290), the system SHALL set y back to that limit and reverse dy.

#### Scenario: Top wall
- **WHEN** the ball's y becomes 292 with dy = 2
- **THEN** its y is set to 290 and dy becomes -2

### Requirement: Speed limits
After each border check and each paddle collision check, the system SHALL limit the ball's velocity: |dx| between 0.75 and 3, and |dy| between 0.5 and 3. The sign SHALL be kept. An exactly zero component SHALL be left at zero.

#### Scenario: Too slow horizontally
- **WHEN** dx is 0.3
- **THEN** dx becomes 0.75

#### Scenario: Too fast vertically
- **WHEN** dy is -4.5
- **THEN** dy becomes -3
