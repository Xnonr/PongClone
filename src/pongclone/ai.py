"""Computer opponents: which commands an AI paddle sends when it acts."""

from pongclone import config, physics
from pongclone.model import Ball, Direction, Paddle, Side


def predict_intercept_y(ball: Ball, target_x: float) -> float:
    """The y at which `ball` first reaches `target_x`.

    Runs the game's own movement and wall rules on a copy. Nothing changes the ball's
    velocity before it meets a paddle, so this is exact, wall clamping included.
    """
    probe = Ball(ball.x, ball.y, ball.dx, ball.dy)
    if probe.dx == 0:
        return probe.y
    distance = abs(target_x - probe.x)
    for _ in range(int(distance / abs(probe.dx)) + 2):
        if (probe.x >= target_x) if probe.dx > 0 else (probe.x <= target_x):
            break
        physics.step(probe)
        physics.bounce_off_walls(probe)
    return probe.y


def _track(paddle: Paddle, target_y: float) -> Direction | None:
    """Move toward `target_y` outside a ±50 dead zone."""
    if target_y > paddle.y + config.AI_DEAD_ZONE:
        return Direction.UP
    if target_y < paddle.y - config.AI_DEAD_ZONE:
        return Direction.DOWN
    return None


def _recentre(paddle: Paddle) -> Direction | None:
    if paddle.y < 0:
        return Direction.UP
    if paddle.y > 0:
        return Direction.DOWN
    return None


def _on_own_half(ball: Ball, side: Side) -> bool:
    return ball.x < 0 if side is Side.A else ball.x > 0


def simple_moves(ball: Ball, paddle: Paddle, heading: Side, *, advanced: bool) -> list[Direction]:
    """Follow the ball's y; in Advanced mode also step toward or away from the net."""
    moves = [d for d in (_track(paddle, ball.y),) if d]
    if not advanced:
        return moves
    side = paddle.side
    in_front = ball.x > paddle.face_x if side is Side.A else ball.x < paddle.face_x
    approaching = heading is side and _on_own_half(ball, side) and in_front
    toward_net = Direction.RIGHT if side is Side.A else Direction.LEFT
    away_from_net = Direction.LEFT if side is Side.A else Direction.RIGHT
    if approaching and abs(paddle.x - ball.x) <= config.SIMPLE_AI_HOLD_DISTANCE:
        return moves
    moves.append(toward_net if approaching else away_from_net)
    return moves


def predictive_moves(
    ball: Ball, paddle: Paddle, heading: Side, predicted_y: float
) -> list[Direction]:
    """Go to the predicted intercept while the ball comes this way; otherwise recentre."""
    side = paddle.side
    if heading is side:
        if _on_own_half(ball, side):
            return [d for d in (_track(paddle, predicted_y),) if d]
        return []
    return [d for d in (_recentre(paddle),) if d]
