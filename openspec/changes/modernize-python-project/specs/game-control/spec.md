# Spec Delta

## MODIFIED Requirements

### Requirement: Main loop order
Player keys SHALL be bound once, when the match starts. While the game is running and not paused, each frame SHALL do these steps in order:
1. move the ball
2. check the borders and scoring
3. check paddle collisions
4. run the AI (if any)

The screen SHALL be redrawn every frame, whether or not the game is paused.

#### Scenario: Paused frame
- **WHEN** the game is paused
- **THEN** the ball, the paddles and the AI stay frozen, and the screen keeps being redrawn
