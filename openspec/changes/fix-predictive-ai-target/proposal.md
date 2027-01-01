# Proposal

## Why

The Predictive AI is supposed to know where the ball will be when it arrives. But it works out where the ball crosses the **baseline** (x = ±650), while a paddle actually meets the ball at its front face (about x = ±590). In a simulation of 20,000 random centre-line crossings, the predicted y was off by up to **241 units** from where the ball really reaches the paddle. The paddle only covers ±50 around its centre, so the "perfect" AI misses shots it should return. A separate typo (`xCorBasline`) means the left baseline is never used, which adds up to about 38 more units of error for balls moving left.

## What Changes

- The prediction targets the front face of the paddle the ball is moving toward, not the baseline.
- The prediction uses the correct side for balls moving left (this removes the `xCorBasline` typo).
- The bounce calculation is replaced with an exact fold of the ball's path into the rally band, removing the branch-heavy bounce-counting formula.
- The prediction becomes a pure function, so it can be unit-tested without a turtle window.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `ai-opponents`: the "Trajectory prediction" requirement now targets the receiving paddle's front face, applies in both directions, and has an accuracy limit.

## Impact

- `src/Pong_Clone.ipynb`: the `predictBallMovement` cell. `Pong_Clone.py` gets the fix when the `sync-script-with-notebook` change regenerates it.
- New `tests/test_prediction.py`, using only the standard library (`unittest`).
- Gameplay: the Predictive AI returns more shots, and in the 0-player Predictive mode rallies really do keep going. The Simple AI is unaffected.
