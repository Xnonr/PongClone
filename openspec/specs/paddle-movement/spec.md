# paddle-movement Specification

## Purpose
Move the paddles one step per key press, keeping them inside their allowed area.

## Requirements

### Requirement: Key bindings
Paddle A SHALL be controlled with W (up) and S (down), plus A (left) and D (right) in Advanced mode. Paddle B SHALL be controlled with the Up and Down arrows, plus the Left and Right arrows in Advanced mode. Keys SHALL be bound only for paddles that humans control.

#### Scenario: AI paddle ignores keys
- **WHEN** the player count is 1 and the user presses the Up arrow
- **THEN** paddle B does not move because of the key press

### Requirement: Discrete vertical steps
Each up or down command SHALL move the paddle 50 units. A paddle SHALL only move up while its y is below top - 50 and only move down while its y is above bottom + 50, which keeps its centre between -250 and 250.

#### Scenario: Upper limit
- **WHEN** paddle A is at y = 250 and W is pressed
- **THEN** paddle A stays at y = 250

### Requirement: Lateral movement in Advanced mode
In Advanced mode, each left or right command SHALL move the paddle 50 units along x. Paddle A SHALL stay between -600 and -50, and paddle B between 50 and 600. In Classic mode, left and right commands SHALL do nothing.

#### Scenario: Paddle cannot cross the net
- **WHEN** paddle A is at x = -50 and D is pressed
- **THEN** paddle A stays at x = -50

### Requirement: Movement blocked while paused
The system SHALL ignore paddle movement commands while the game is paused.

#### Scenario: Paused key press
- **WHEN** the game is paused and S is pressed
- **THEN** paddle A does not move

### Requirement: Anti-tunnelling on approach
When paddle A moves right or paddle B moves left (toward the net), the system SHALL first check the ball. If the ball is on that paddle's half and within 60 units of the paddle along x (or behind it), the system SHALL move the ball to 60 units in front of the paddle, so a fast-approaching paddle cannot pass over the ball.

#### Scenario: Ball pushed ahead
- **WHEN** the ball is at x = 560, paddle B is at x = 600, and the Left arrow is pressed
- **THEN** the ball is moved to x = 540 before paddle B moves
