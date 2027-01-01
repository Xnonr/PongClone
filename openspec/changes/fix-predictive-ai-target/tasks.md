# Tasks

## 1. Pure prediction function

- [x] 1.1 Add `pongclone.ai.predict_intercept_y(ball, target_x)`, which runs the game's movement and wall rules on a copy and uses no turtle. Check that `tests/test_ai.py` imports it with no display.
- [x] 1.2 Add tests for a direct shot, one bounce, a ball heading left, and 5,000 random shots compared exactly with a frame-by-frame run. Check that `uv run pytest` passes.

## 2. Wire into the game

- [x] 2.1 `Game._update_prediction` targets the receiving paddle's `face_x` when |x| < 5. Check that `grep -rn xCorBasline src` finds nothing.
- [x] 2.2 0-player Predictive self-play scores no point in 20,000 frames. Check `tests/test_game.py::test_predictive_self_play_keeps_rally_going`.
- [ ] 2.3 Play 1-player Predictive Advanced by hand: move paddle A sideways and check that paddle B still lines up with incoming balls.

## Workflow follow-up

- Archive with `openspec archive fix-predictive-ai-target` after the manual check and review.
