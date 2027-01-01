# paddle-collision Specification

## Purpose
Detect when the ball hits a paddle, send it back with a new angle and speed, and track which side hit last.

## Requirements

### Requirement: Hit detection
The system SHALL count a hit when the ball's centre is within ±50 units of a paddle's centre vertically and within ±10 units horizontally.

#### Scenario: Edge of paddle
- **WHEN** paddle B is at (600, 0) and the ball is at (595, 48)
- **THEN** a hit on paddle B is registered

### Requirement: Return velocity
On a hit, the system SHALL place the ball 10 units in front of the paddle, toward the net, and set dx = -dx × the paddle's swing strength.

#### Scenario: Strong return
- **WHEN** the ball hits paddle A with dx = -2 and paddle A's strength is 2.0
- **THEN** dx becomes 4 before the speed limit, then 3 after it

### Requirement: Contact-point angle
On a hit, the system SHALL multiply dy by |paddleY - ballY| / 16.66, so a hit at the centre gives almost no vertical speed and a hit at the edge gives about three times as much. The ball SHALL then travel upward if it hit the paddle's upper half and downward if it hit the lower half.

#### Scenario: Lower-half hit
- **WHEN** the ball hits 30 units below the paddle's centre with dy = 1
- **THEN** dy becomes -1.8 (before the speed limit)

### Requirement: Last-hit tracking
The system SHALL keep a `ballHit` flag: 0 after paddle A returns the ball (the ball is heading to B) and 1 after paddle B returns it (the ball is heading to A).

#### Scenario: Flag after B return
- **WHEN** paddle B hits the ball
- **THEN** `ballHit` is 1

### Requirement: Hit feedback sound
A hit on paddle B SHALL play `ButtonClickOff.mp3`, and a hit on paddle A SHALL play `ButtonClickOn.mp3`.

#### Scenario: Sound on A hit
- **WHEN** paddle A hits the ball
- **THEN** `ButtonClickOn.mp3` plays without blocking the game
