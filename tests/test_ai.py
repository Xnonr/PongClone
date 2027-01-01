import random

import pytest

from pongclone import ai, physics
from pongclone.model import Ball, Direction, Paddle, Side


def simulate_to(ball: Ball, target_x: float) -> float:
    """Frame-by-frame run of the game's movement and wall rules until `target_x`."""
    while (ball.x < target_x) if ball.dx > 0 else (ball.x > target_x):
        physics.step(ball)
        physics.bounce_off_walls(ball)
    return ball.y


def test_direct_shot() -> None:
    # 590 units at dx=2 is 295 frames; dy=0.1 climbs 29.5 with no bounce.
    assert ai.predict_intercept_y(Ball(0, 0, 2, 0.1), 590) == pytest.approx(29.5)


def test_one_bounce_off_top() -> None:
    # Passes 290 on frame 291 and is clamped back to it, then falls 4 frames: 286.
    assert ai.predict_intercept_y(Ball(0, 0, 2, 1), 590) == pytest.approx(286)


def test_ball_heading_left_uses_left_face() -> None:
    assert ai.predict_intercept_y(Ball(0, 0, -2, 0.1), -590) == pytest.approx(29.5)


def test_prediction_matches_the_real_path() -> None:
    rng = random.Random(7)
    worst = 0.0
    for _ in range(5000):
        dx = rng.choice((-1, 1)) * rng.uniform(0.75, 3)
        dy = rng.choice((-1, 1)) * rng.uniform(0.5, 3)
        x, y = rng.uniform(-4.9, 4.9), rng.uniform(-280, 280)
        target = 590 if dx > 0 else -590
        predicted = ai.predict_intercept_y(Ball(x, y, dx, dy), target)
        actual = simulate_to(Ball(x, y, dx, dy), target)
        worst = max(worst, abs(predicted - actual))
    assert worst <= 1e-9


def test_simple_ai_tracks_outside_dead_zone() -> None:
    paddle = Paddle(Side.B)
    assert ai.simple_moves(Ball(0, 120), paddle, Side.B, advanced=False) == [Direction.UP]
    assert ai.simple_moves(Ball(0, 40), paddle, Side.B, advanced=False) == []


def test_simple_ai_advances_then_holds() -> None:
    paddle = Paddle(Side.B)
    far = ai.simple_moves(Ball(200, 0), paddle, Side.B, advanced=True)
    near = ai.simple_moves(Ball(540, 0), paddle, Side.B, advanced=True)
    leaving = ai.simple_moves(Ball(200, 0), paddle, Side.A, advanced=True)
    assert far == [Direction.LEFT]
    assert near == []
    assert leaving == [Direction.RIGHT]


def test_predictive_ai_tracks_then_recentres() -> None:
    paddle = Paddle(Side.B, y=150)
    assert ai.predictive_moves(Ball(100, 0), paddle, Side.B, predicted_y=-50) == [Direction.DOWN]
    assert ai.predictive_moves(Ball(-100, 0), paddle, Side.B, predicted_y=-50) == []
    assert ai.predictive_moves(Ball(100, 0), paddle, Side.A, predicted_y=0) == [Direction.DOWN]
