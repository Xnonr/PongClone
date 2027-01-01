import pytest

from pongclone.model import Direction, Paddle, Settings, Side


def test_paddles_start_fifty_inside_their_baselines() -> None:
    assert (Paddle(Side.A).x, Paddle(Side.A).y) == (-600, 0)
    assert (Paddle(Side.B).x, Paddle(Side.B).y) == (600, 0)


def test_vertical_steps_are_fifty_and_stop_at_250() -> None:
    paddle = Paddle(Side.A)
    for _ in range(10):
        paddle.move(Direction.UP, lateral_allowed=False)
    assert paddle.y == 250
    for _ in range(20):
        paddle.move(Direction.DOWN, lateral_allowed=False)
    assert paddle.y == -250


def test_lateral_moves_need_advanced_mode() -> None:
    paddle = Paddle(Side.A)
    paddle.move(Direction.RIGHT, lateral_allowed=False)
    assert paddle.x == -600


@pytest.mark.parametrize(
    ("side", "toward_net", "away", "net_limit", "base_limit"),
    [
        (Side.A, Direction.RIGHT, Direction.LEFT, -50, -600),
        (Side.B, Direction.LEFT, Direction.RIGHT, 50, 600),
    ],
)
def test_paddle_stays_on_its_half(
    side: Side, toward_net: Direction, away: Direction, net_limit: float, base_limit: float
) -> None:
    paddle = Paddle(side)
    for _ in range(20):
        paddle.move(toward_net, lateral_allowed=True)
    assert paddle.x == net_limit
    for _ in range(20):
        paddle.move(away, lateral_allowed=True)
    assert paddle.x == base_limit


def test_strength_steps_between_half_and_double() -> None:
    paddle = Paddle(Side.A)
    assert paddle.adjust_strength(stronger=True)
    assert paddle.strength == 2.0
    assert not paddle.adjust_strength(stronger=True)
    assert paddle.adjust_strength(stronger=False)
    assert paddle.adjust_strength(stronger=False)
    assert paddle.strength == 0.5
    assert not paddle.adjust_strength(stronger=False)


@pytest.mark.parametrize(
    ("players", "a", "b"), [(0, False, False), (1, True, False), (2, True, True)]
)
def test_who_is_human(players: int, a: bool, b: bool) -> None:
    settings = Settings(players=players)
    assert (settings.is_human(Side.A), settings.is_human(Side.B)) == (a, b)


def test_player_count_is_validated() -> None:
    with pytest.raises(ValueError, match="players"):
        Settings(players=3)
