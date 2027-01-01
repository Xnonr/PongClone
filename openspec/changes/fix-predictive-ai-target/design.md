# Design

## Context

`predictBallMovement` runs once, when the ball is within 5 units of the centre line. It stores the result in the global `ballScoreYCor`, which `predictiveOpponentAI` then chases. For motivation and the measured error, see proposal.md. Nothing changes the ball's velocity between the centre line and the receiving paddle: speed limits only change it at a wall or paddle contact, and a wall bounce only flips the sign of `dy`. That means the path can be calculated exactly.

## Goals / Non-Goals

**Goals:**
- Predict the y at which the ball reaches the receiving paddle's front face, in both directions.
- Make the prediction testable without Tk.

**Non-Goals:**
- Changing how often the AI acts (once every 26 frames) or its ±50 dead zone. That's what keeps the AI beatable.
- Predicting again after the centre-line check. The Predictive AI never moves sideways, so the target x doesn't change during a rally.
- Changing the Simple AI.

## Decisions

### Target the receiving paddle's front face, read from the paddle
The target x is `paddleB.xcor() - 10` when `dx > 0` and `paddleA.xcor() + 10` when `dx < 0`. These are the same offsets `paddleBallCollision` uses.
*Alternative:* hard-code ±590. Rejected: in Advanced mode a human opponent's paddle can be anywhere between 50 and 600 from the centre, and a fixed value would move out of step with the border constants.

### Simulate the path instead of counting bounces
Run the game's own `step` and `bounce_off_walls` on a copy of the ball until it reaches the target x. Nothing changes the velocity before the paddle, so the result is exact, including the wall clamping. It takes at most about 800 cheap steps, once per centre-line crossing.
*Alternatives:* fix the `numBounces` / `wholeRatio` arithmetic, or fold the path with a triangle wave. Both were rejected. The fold was implemented first, and it was up to 11 units off because it ignores the clamp. Combined with the AI's ±50 dead zone, that lost a point in 0-player Predictive self-play.

### Pure function plus a thin wrapper
`pongclone.ai.predict_intercept_y(ball, target_x)` uses no turtle. `predictBallMovement` keeps its current role: it reads the objects, calls the function and sets `ballScoreYCor`. This lets `tests/test_prediction.py` import and test the function. It lives in the package's pure core (see `modernize-python-project`).

## Risks / Trade-offs

- [The prediction drifts from the real movement rules] → It calls the same `physics` functions the game uses, and a test compares it with a separate frame-by-frame run over 5,000 random shots.
- [A stronger AI is harder to beat in 1-player Predictive mode] → That's intended. Its 26-frame reaction delay and 50-unit steps still limit it.
