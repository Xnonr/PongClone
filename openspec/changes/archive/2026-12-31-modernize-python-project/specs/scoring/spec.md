# Spec Delta

## MODIFIED Requirements

### Requirement: Re-serve after a point
After a point, the system SHALL play `AirPlaneDing.mp3`, put the ball back at (0, 0) and serve toward the player who just scored: rightward (+dx) after B scores and leftward (-dx) after A scores. The serve uses a random vertical angle (see ball-physics). The system SHALL also flip which side the ball is heading toward.

#### Scenario: Serve after B scores
- **WHEN** player B scores
- **THEN** the ball restarts at the centre moving right, toward paddle B
