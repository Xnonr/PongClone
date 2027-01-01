# ai-opponents Specification

## Purpose
Control the paddles that no human plays, using either a reactive (Simple) or a trajectory-predicting (Predictive) strategy.

## Requirements

### Requirement: AI assignment
When the player count is 1, the AI SHALL control paddle B. When it is 0, the AI SHALL control both paddles. When it is 2, no AI SHALL run.

#### Scenario: Two humans
- **WHEN** the player count is 2
- **THEN** no AI logic runs during the match

### Requirement: Reaction cadence
The AI SHALL act once every 26 unpaused frames (`baseAISpeed`). Each time it acts, it SHALL send at most one vertical command and at most one lateral command per paddle, each moving 50 units as a human key press would.

#### Scenario: Throttled response
- **WHEN** 25 frames have passed since the AI last acted
- **THEN** the AI does not move any paddle in that frame

### Requirement: Simple AI
The Simple AI SHALL move its paddle up if the ball is more than 50 units above the paddle's centre, and down if it is more than 50 units below. In Advanced mode it SHALL also randomise its swing strength. It SHALL hold its x position when the ball is approaching and within 75 units in front of it, move toward the net when the ball is approaching and further away, and otherwise move back toward its baseline.

#### Scenario: Tracking the ball
- **WHEN** paddle B is at y = 0, the ball is at y = 120, and the AI acts
- **THEN** paddle B moves to y = 50

### Requirement: Trajectory prediction
When Predictive mode is on and the ball is within 5 units of the centre line (|x| < 5), the system SHALL calculate the y position where the ball will reach the front face of the paddle it is heading toward. That face is the receiving paddle's x minus 10 for paddle B, or plus 10 for paddle A. The calculation SHALL account for bounces off the sidelines at ±290, and the result SHALL be stored as `ballScoreYCor`.

#### Scenario: Direct shot
- **WHEN** the ball crosses the centre line and will reach the receiving paddle's face before touching a sideline
- **THEN** `ballScoreYCor` = ballY + timeToPaddleFace × dy

#### Scenario: Ball heading left
- **WHEN** the ball crosses the centre line with dx < 0 and paddle A is at x = -600
- **THEN** the prediction is for the point where the ball reaches x = -590, not x = 650 or -650

#### Scenario: Bounce path accuracy
- **WHEN** the ball crosses the centre line with |dx| between 0.75 and 3 and |dy| between 0.5 and 3, and bounces off the sidelines any number of times
- **THEN** `ballScoreYCor` equals the y at which a frame-by-frame run of the game's movement and wall rules reaches the receiving paddle's face

### Requirement: Predictive AI
The Predictive AI SHALL move its paddle toward `ballScoreYCor`, using the same ±50 dead zone as the Simple AI, while the ball is on its half and heading toward it. Once the opponent is the target, it SHALL move its paddle back toward y = 0. It SHALL NOT move laterally or change swing strength.

#### Scenario: Recentering
- **WHEN** paddle B has just returned the ball and is at y = 150
- **THEN** on its next action it moves to y = 100, heading back to y = 0

#### Scenario: Perfect self-play
- **WHEN** the player count is 0 and the AI mode is Predictive
- **THEN** both paddles keep returning the ball, and the rally can repeat forever
