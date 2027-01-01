"""Ball motion, wall bounces, speed limits and paddle contact."""

import math
import random

from pongclone import config
from pongclone.model import Ball, Paddle, Side


def step(ball: Ball) -> None:
    """Advance the ball by one frame."""
    ball.x += ball.dx
    ball.y += ball.dy


def bounce_off_walls(ball: Ball) -> None:
    """Clamp to the rally band and reverse dy when the ball passes a sideline."""
    if ball.y > config.BALL_TOP or ball.y < config.BALL_BOTTOM:
        ball.y = min(max(ball.y, config.BALL_BOTTOM), config.BALL_TOP)
        ball.dy = -ball.dy


def _clamp_magnitude(value: float, low: float, high: float) -> float:
    """Keep |value| within [low, high] with its sign; zero stays zero."""
    if value == 0:
        return 0.0
    return math.copysign(min(max(abs(value), low), high), value)


def limit_speed(ball: Ball) -> None:
    ball.dx = _clamp_magnitude(ball.dx, config.MIN_DX, config.MAX_SPEED)
    ball.dy = _clamp_magnitude(ball.dy, config.MIN_DY, config.MAX_SPEED)


def serve(ball: Ball, toward: Side, rng: random.Random) -> None:
    """Restart from the centre toward `toward`, with a random vertical angle."""
    sign = 1.0 if toward is Side.B else -1.0
    ball.x = ball.y = 0.0
    ball.dx = sign * config.DEFAULT_BALL_SPEED
    ball.dy = sign * config.DEFAULT_BALL_SPEED * rng.uniform(-1, 1)


def is_hit(ball: Ball, paddle: Paddle) -> bool:
    return (
        abs(ball.y - paddle.y) <= config.PADDLE_HALF_HEIGHT
        and abs(ball.x - paddle.x) <= config.PADDLE_HALF_WIDTH
    )


def apply_contact_angle(ball: Ball, contact_y: float, paddle_y: float) -> None:
    """Scale dy by the distance from the paddle's centre; upper half sends the ball up."""
    ball.dy *= abs(paddle_y - contact_y) / config.CONTACT_ANGLE_DIVISOR
    offset = contact_y - paddle_y
    upper_half = 0 < offset <= config.PADDLE_HALF_HEIGHT
    lower_half = -config.PADDLE_HALF_HEIGHT <= offset < 0
    if (upper_half and ball.dy < 0) or (lower_half and ball.dy > 0):
        ball.dy = -ball.dy


def return_ball(ball: Ball, paddle: Paddle) -> None:
    """Send the ball back from `paddle`'s face, scaled by its swing strength."""
    contact_y = ball.y
    ball.x = paddle.face_x
    ball.dx *= -paddle.strength
    apply_contact_angle(ball, contact_y, paddle.y)


def push_ahead(ball: Ball, paddle: Paddle) -> None:
    """Stop a paddle moving toward the net from passing over the ball."""
    gap = config.ANTI_TUNNEL_GAP
    if paddle.side is Side.B and ball.x > 0 and ball.x > paddle.x - gap:
        ball.x = paddle.x - gap
    elif paddle.side is Side.A and ball.x < 0 and ball.x < paddle.x + gap:
        ball.x = paddle.x + gap
