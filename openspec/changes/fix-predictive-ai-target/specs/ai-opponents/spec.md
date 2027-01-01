# Spec Delta

## MODIFIED Requirements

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
- **THEN** `ballScoreYCor` is within 15 units of the y at which a frame-by-frame run of the game's movement and wall rules reaches the receiving paddle's face
