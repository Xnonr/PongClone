# playfield Specification

## Purpose
Draw the court, the game objects and the on-screen information (HUD).

## Requirements

### Requirement: Court geometry
The system SHALL define the court borders as left = -650, right = 650, top = 300 and bottom = -300. It SHALL draw a blue court filling those borders, with white markings: a centre net, a centre service line, service lines at x = ±350, baselines at x = ±650, singles sidelines at y = ±225 and doubles sidelines at y = ±300.

#### Scenario: Court drawn
- **WHEN** setup finishes
- **THEN** the blue court and all of its white line markings are visible

### Requirement: Game objects
The system SHALL create:
- paddle A: orange, 100 units tall × 20 units wide, starting at (-600, 0)
- paddle B: orange, the same size, starting at (600, 0)
- the ball: a yellow 20 × 20 square, starting at (0, 0)

#### Scenario: Initial placement
- **WHEN** a match starts
- **THEN** each paddle stands 50 units inside its baseline at y = 0, and the ball is at the centre

### Requirement: Scoreboard
The system SHALL show a scoreboard centred at y = 310 that reads "Player {p1}: {score1}  Player {p2}: {score2}". The player label SHALL be 1 or 2 for a human-controlled paddle and 0 for an AI-controlled paddle.

#### Scenario: One player labels
- **WHEN** the player count is 1
- **THEN** the scoreboard reads "Player 1: 0  Player 0: 0" at the start

#### Scenario: Zero player labels
- **WHEN** the player count is 0
- **THEN** both labels show 0

### Requirement: Control hints
The system SHALL show key hints in a 10-pt Courier font only for human-controlled paddles: up/down keys always, and left/right plus stronger/weaker swing keys in Advanced mode. It SHALL always show "To exit the game press: "q"" and "To pause the game press: "p"" at y = -325.

#### Scenario: Advanced two-player hints
- **WHEN** the game mode is Advanced and the player count is 2
- **THEN** hints for W/S/A/D/R/F appear on the left and hints for the arrow keys/O/L appear on the right

### Requirement: Swing strength indicators
In Advanced mode, the system SHALL show for each paddle a text label "Paddle X / Swing Strength: {value}" and a coloured bar near the top corners (x = ±610). The bar SHALL be green for 0.5, yellow for 1.0 and red for 2.0, and its height SHALL scale with the strength value.

#### Scenario: Initial indicator
- **WHEN** an Advanced match starts
- **THEN** both indicators show strength 1.0 with a yellow bar
