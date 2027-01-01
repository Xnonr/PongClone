# game-control Specification

## Purpose
Run the main game loop and support pausing and quitting.

## Requirements

### Requirement: Main loop order
While the game is running and not paused, each frame SHALL do these steps in order:
1. bind player keys
2. move the ball
3. check the borders and scoring
4. check paddle collisions
5. run the AI (if any)

The screen SHALL be redrawn every frame, whether or not the game is paused.

#### Scenario: Paused frame
- **WHEN** the game is paused
- **THEN** the ball, the paddles and the AI stay frozen, and the screen keeps being redrawn

### Requirement: Pause toggle
Pressing P SHALL switch the pause state. When the game pauses, the system SHALL show "GAME  PAUSED" in a 50-pt Courier font at the centre, in front of the other objects. When the game resumes, it SHALL remove that message.

#### Scenario: Pause and resume
- **WHEN** P is pressed twice
- **THEN** the game pauses and shows the message, then resumes and hides it

### Requirement: Quit
Pressing Q SHALL end the main loop, after which the program hands control to `turtle.done()` so it closes without raising errors.

#### Scenario: Quit during play
- **WHEN** Q is pressed
- **THEN** the loop stops after the current frame and gameplay ends
