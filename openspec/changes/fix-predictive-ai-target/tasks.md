# Tasks

## 1. Pure prediction function

- [ ] 1.1 In `src/Pong_Clone.ipynb`, add `predictInterceptY(x, y, dx, dy, targetX, top, bottom)`, which folds `y + t·dy` into [bottom + 10, top - 10] with no turtle calls. Put it in a cell that can be imported or run without opening the game window, and check that `python3 -c` can call it with no display.
- [ ] 1.2 Add `tests/test_prediction.py` (standard-library `unittest`). It should cover a direct shot, one bounce, several bounces, and a ball heading left. It should also run a randomised comparison (at least 5,000 cases) against a frame-by-frame simulation of `moveBall` and the wall rules of `borderChecking`, allowing at most 15 units of error. Check that `python3 -m unittest discover tests` passes.

## 2. Wire into the game

- [ ] 2.1 Rewrite `predictBallMovement` so it picks the target from `ball.dx` (`paddleB.xcor() - 10` or `paddleA.xcor() + 10`), calls `predictInterceptY` and sets `ballScoreYCor`. Remove the old bounce-counting code and the `xCorBasline` variable. Check that `grep -n xCorBasline src/Pong_Clone.ipynb` finds nothing.
- [ ] 2.2 Update the main loop and the `predictBallMovement` call so the paddles are passed in. Then play 0-player Predictive Classic for 2 minutes and check that no point is scored.
- [ ] 2.3 Play 1-player Predictive Advanced: move paddle A sideways and check that paddle B still lines up with balls coming toward it.

## Workflow follow-up

- Apply `sync-script-with-notebook` (or regenerate `Pong_Clone.py` by hand) so the Docker image includes the fix.
- Archive with `openspec archive fix-predictive-ai-target` after review. This merges the delta into `openspec/specs/ai-opponents/spec.md`.
