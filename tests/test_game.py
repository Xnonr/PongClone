import random

from pongclone import config
from pongclone.game import Event, Game
from pongclone.model import AIMode, Direction, GameMode, Settings, Side


def make(players: int = 2, mode: GameMode = GameMode.CLASSIC, ai: AIMode = AIMode.SIMPLE) -> Game:
    return Game(Settings(players=players, mode=mode, ai=ai), rng=random.Random(3))


def test_opening_serve_goes_right() -> None:
    game = make()
    assert game.ball.dx > 0
    assert game.heading is Side.B


def test_point_for_a_serves_toward_a() -> None:
    game = make()
    game.ball.x, game.ball.dx = 649, 3
    events = game.tick()
    assert Event.POINT_SCORED in events
    assert game.scores == {Side.A: 1, Side.B: 0}
    assert (game.ball.x, game.ball.y) == (0, 0)
    assert game.ball.dx < 0


def test_point_for_b_serves_toward_b() -> None:
    game = make()
    game.ball.x, game.ball.dx = -649, -3
    game.tick()
    assert game.scores[Side.B] == 1
    assert game.ball.dx > 0


def test_scoreboard_labels() -> None:
    assert make(players=1).scoreboard_text() == "Player 1: 0  Player 0: 0"
    assert make(players=0).scoreboard_text() == "Player 0: 0  Player 0: 0"
    assert make(players=2).scoreboard_text() == "Player 1: 0  Player 2: 0"


def test_paddle_hit_flips_heading_and_reports_sound() -> None:
    game = make()
    paddle_b = game.paddles[Side.B]
    game.ball.x, game.ball.y, game.ball.dx, game.ball.dy = paddle_b.x - 2, 0, 3, 1
    events = game.tick()
    assert Event.PADDLE_B_HIT in events
    assert game.heading is Side.A
    assert game.ball.dx < 0


def test_pause_freezes_ball_and_paddles() -> None:
    game = make()
    game.toggle_pause()
    before = (game.ball.x, game.ball.y)
    assert game.tick() == []
    game.move(Side.A, Direction.UP)
    assert (game.ball.x, game.ball.y) == before
    assert game.paddles[Side.A].y == 0


def test_classic_mode_blocks_lateral_and_strength() -> None:
    game = make()
    game.move(Side.A, Direction.RIGHT)
    assert game.paddles[Side.A].x == -600
    assert game.change_strength(Side.A, stronger=True) == []


def test_advanced_strength_change_reports_event() -> None:
    game = make(mode=GameMode.ADVANCED)
    assert game.change_strength(Side.B, stronger=True) == [Event.STRENGTH_CHANGED]
    assert game.paddles[Side.B].strength == 2.0


def test_no_ai_with_two_players() -> None:
    assert make(players=2).ai_sides == []
    assert make(players=1).ai_sides == [Side.B]
    assert make(players=0).ai_sides == [Side.A, Side.B]


def test_ai_acts_every_26_frames() -> None:
    game = make(players=1)
    game.ball.y = 200
    game.ball.dy = 0
    for _ in range(config.AI_REACTION_FRAMES - 1):
        game.tick()
        game.ball.y = 200  # Keep the target still.
    assert game.paddles[Side.B].y == 0
    game.tick()
    assert game.paddles[Side.B].y == 50


def test_predictive_self_play_keeps_rally_going() -> None:
    game = make(players=0, ai=AIMode.PREDICTIVE)
    for _ in range(20_000):
        game.tick()
    assert game.scores == {Side.A: 0, Side.B: 0}


def test_quit_stops_ticks() -> None:
    game = make()
    game.quit()
    assert not game.running
    assert game.tick() == []
