import random

import pytest

from pongclone import physics
from pongclone.model import Ball, Paddle, Side


def test_step_adds_velocity() -> None:
    ball = Ball(0, 0, 3, -1.5)
    physics.step(ball)
    assert (ball.x, ball.y) == (3, -1.5)


def test_top_wall_clamps_and_reverses() -> None:
    ball = Ball(0, 292, 1, 2)
    physics.bounce_off_walls(ball)
    assert (ball.y, ball.dy) == (290, -2)


def test_bottom_wall_clamps_and_reverses() -> None:
    ball = Ball(0, -295, 1, -2)
    physics.bounce_off_walls(ball)
    assert (ball.y, ball.dy) == (-290, 2)


@pytest.mark.parametrize(
    ("dx", "dy", "want"),
    [(0.3, 1, (0.75, 1)), (1, -4.5, (1, -3)), (-5, 0.1, (-3, 0.5)), (0, 0, (0, 0))],
)
def test_speed_limits_keep_sign(dx: float, dy: float, want: tuple[float, float]) -> None:
    ball = Ball(0, 0, dx, dy)
    physics.limit_speed(ball)
    assert (ball.dx, ball.dy) == pytest.approx(want)


@pytest.mark.parametrize(("toward", "sign"), [(Side.B, 1), (Side.A, -1)])
def test_serve_from_centre_toward_side(toward: Side, sign: int) -> None:
    ball = Ball(640, 100, 1, 1)
    physics.serve(ball, toward, random.Random(1))
    assert (ball.x, ball.y) == (0, 0)
    assert ball.dx == sign * 3.0
    assert abs(ball.dy) <= 3.0


def test_hit_at_paddle_edge() -> None:
    assert physics.is_hit(Ball(595, 48), Paddle(Side.B))
    assert not physics.is_hit(Ball(595, 51), Paddle(Side.B))
    assert not physics.is_hit(Ball(585, 0), Paddle(Side.B))


def test_strong_return_doubles_then_limits() -> None:
    ball = Ball(-600, 0, -2, 1)
    paddle = Paddle(Side.A, strength=2.0)
    physics.return_ball(ball, paddle)
    assert ball.x == -590
    assert ball.dx == 4
    physics.limit_speed(ball)
    assert ball.dx == 3


def test_lower_half_hit_sends_ball_down() -> None:
    ball = Ball(600, -30, 2, 1)
    physics.apply_contact_angle(ball, contact_y=-30, paddle_y=0)
    assert ball.dy == pytest.approx(-1.8, abs=0.01)


def test_upper_half_hit_sends_ball_up() -> None:
    ball = Ball(600, 30, 2, -1)
    physics.apply_contact_angle(ball, contact_y=30, paddle_y=0)
    assert ball.dy == pytest.approx(1.8, abs=0.01)


def test_push_ahead_moves_ball_in_front_of_paddle_b() -> None:
    ball = Ball(560, 0)
    physics.push_ahead(ball, Paddle(Side.B))
    assert ball.x == 540


def test_push_ahead_leaves_far_ball_alone() -> None:
    ball = Ball(-100, 0)
    physics.push_ahead(ball, Paddle(Side.A))
    assert ball.x == -100
