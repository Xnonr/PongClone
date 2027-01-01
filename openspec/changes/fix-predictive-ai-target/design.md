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

### Fold the path instead of counting bounces
Work out the unbounded position `y* = y + t·dy`, where `t = |targetX - x| / |dx|`. Then reflect it into the band [-290, 290] using a triangle wave with period `4·290`. This is exact for ideal bounces, branch-free, and short.
*Alternative:* fix the existing `numBounces` / `wholeRatio` arithmetic. Rejected: it's hard to check, and the simulation showed about 12 units of error remaining even with the typo fixed.

### Pure function plus a thin wrapper
Add `predictInterceptY(x, y, dx, dy, targetX, top, bottom) -> float` with no turtle access. `predictBallMovement` keeps its current role: it reads the objects, calls the function and sets `ballScoreYCor`. This lets `tests/test_prediction.py` import and test the function. The function has to sit in the module above the game-start code, or be guarded so it can be imported alone. tasks.md 1.1 covers this.

## Risks / Trade-offs

- [The game clamps y to ±290 on the frame it crosses the wall, so the real path shifts by up to one `dy` step per bounce] → The accuracy limit in the spec is 15 units, well inside the paddle's ±50 reach. The test compares against a frame-by-frame simulation that uses the game's own clamping rules.
- [A stronger AI is harder to beat in 1-player Predictive mode] → That's intended. Its 26-frame reaction delay and 50-unit steps still limit it.
- [Importing the game module for tests opens a window] → Keep the pure function importable without starting the game (task 1.1).
