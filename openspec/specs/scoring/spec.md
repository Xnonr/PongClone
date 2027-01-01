# scoring Specification

## Purpose
Give a point when the ball passes a baseline, then serve again.

## Requirements

### Requirement: Point award
When the ball's x goes past the right border (650), the system SHALL add 1 to player A's score. When it goes past the left border (-650), the system SHALL add 1 to player B's score. There SHALL be no winning score; a match lasts until the user quits.

#### Scenario: A scores
- **WHEN** the ball's x becomes 651
- **THEN** score1 goes up by 1

### Requirement: Re-serve after a point
After a point, the system SHALL play `AirPlaneDing.mp3`, put the ball back at (0, 0) and serve toward the player who just scored: rightward (+dx) after B scores and leftward (-dx) after A scores. The serve uses a random vertical angle (see ball-physics). The system SHALL also flip which side the ball is heading toward.

#### Scenario: Serve after B scores
- **WHEN** player B scores
- **THEN** the ball restarts at the centre moving right, toward paddle B

### Requirement: Scoreboard refresh
After every point, the system SHALL redraw the scoreboard with the updated scores.

#### Scenario: Updated display
- **WHEN** the score goes from 0–0 to 1–0 in a one-player match
- **THEN** the scoreboard reads "Player 1: 1  Player 0: 0"
