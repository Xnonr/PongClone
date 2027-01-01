# swing-strength Specification

## Purpose
In Advanced mode, let each side choose how hard it returns the ball.

## Requirements

### Requirement: Strength levels
Each paddle SHALL have a swing strength of 0.5, 1.0 or 2.0, starting at 1.0.

#### Scenario: Initial strength
- **WHEN** a match starts
- **THEN** both paddles have strength 1.0

### Requirement: Adjusting strength
In Advanced mode, a "stronger" command SHALL double the paddle's strength (up to 2.0) and a "weaker" command SHALL halve it (down to 0.5). Paddle A SHALL use R (stronger) and F (weaker). Paddle B SHALL use O (stronger) and L (weaker). Commands SHALL be ignored while the game is paused.

#### Scenario: Step up
- **WHEN** paddle A's strength is 1.0 and R is pressed
- **THEN** paddle A's strength becomes 2.0

#### Scenario: At maximum
- **WHEN** paddle B's strength is 2.0 and O is pressed
- **THEN** the strength stays 2.0 and the indicator is not redrawn

### Requirement: Indicator refresh
Whenever a strength changes, the system SHALL redraw both strength bars and labels to show the new values.

#### Scenario: Indicator turns green
- **WHEN** paddle A's strength drops to 0.5
- **THEN** paddle A's bar is green and its label reads "Swing Strength: 0.5"

### Requirement: AI strength randomisation
In Advanced mode, each time an AI paddle acts, the system SHALL randomly send it either a "stronger" or a "weaker" command with equal chance.

#### Scenario: AI changes strength
- **WHEN** the Simple AI acts for paddle B in Advanced mode
- **THEN** paddle B's strength moves one step up or down (within 0.5–2.0)
