"""Match state and the per-frame rules. Pure: the shell turns returned events into output."""

import random
from enum import Enum, auto

from pongclone import ai, config, physics
from pongclone.model import AIMode, Ball, Direction, Paddle, Settings, Side


class Event(Enum):
    PADDLE_A_HIT = auto()
    PADDLE_B_HIT = auto()
    POINT_SCORED = auto()
    STRENGTH_CHANGED = auto()


HIT_EVENT = {Side.A: Event.PADDLE_A_HIT, Side.B: Event.PADDLE_B_HIT}


class Game:
    def __init__(self, settings: Settings, rng: random.Random | None = None) -> None:
        self.settings = settings
        self.rng = rng or random.Random()
        self.ball = Ball()
        self.paddles = {side: Paddle(side) for side in Side}
        self.scores = dict.fromkeys(Side, 0)
        # The side the ball is travelling toward; the first serve goes to B.
        self.heading = Side.B
        self.paused = False
        self.running = True
        self.predicted_y = 0.0
        self._ai_countdown = config.AI_REACTION_FRAMES

    # --- who plays ---------------------------------------------------------------

    @property
    def ai_sides(self) -> list[Side]:
        return [side for side in Side if not self.settings.is_human(side)]

    def scoreboard_label(self, side: Side) -> int:
        """1 or 2 for a human-controlled paddle, 0 for an AI one."""
        if not self.settings.is_human(side):
            return 0
        return 1 if side is Side.A else 2

    def scoreboard_text(self) -> str:
        a, b = Side.A, Side.B
        return (
            f"Player {self.scoreboard_label(a)}: {self.scores[a]}  "
            f"Player {self.scoreboard_label(b)}: {self.scores[b]}"
        )

    # --- commands ----------------------------------------------------------------

    def move(self, side: Side, direction: Direction) -> None:
        """A key press or an AI decision; ignored while paused."""
        if self.paused:
            return
        paddle = self.paddles[side]
        if not direction.is_vertical and not self.settings.advanced:
            return
        if paddle.moving_toward_net(direction):
            physics.push_ahead(self.ball, paddle)
        paddle.move(direction, lateral_allowed=self.settings.advanced)

    def change_strength(self, side: Side, *, stronger: bool) -> list[Event]:
        if self.paused or not self.settings.advanced:
            return []
        changed = self.paddles[side].adjust_strength(stronger=stronger)
        return [Event.STRENGTH_CHANGED] if changed else []

    def toggle_pause(self) -> None:
        self.paused = not self.paused

    def quit(self) -> None:
        self.running = False

    # --- one frame ---------------------------------------------------------------

    def tick(self) -> list[Event]:
        if self.paused or not self.running:
            return []
        events: list[Event] = []
        ball = self.ball
        physics.step(ball)
        physics.bounce_off_walls(ball)
        if (scorer := self._scorer()) is not None:
            self.scores[scorer] += 1
            physics.serve(ball, toward=scorer, rng=self.rng)
            self.heading = self.heading.other
            events.append(Event.POINT_SCORED)
        physics.limit_speed(ball)
        for side in (Side.B, Side.A):
            paddle = self.paddles[side]
            if physics.is_hit(ball, paddle):
                physics.return_ball(ball, paddle)
                self.heading = side.other
                events.append(HIT_EVENT[side])
        physics.limit_speed(ball)
        if self.ai_sides:
            events += self._run_ai()
        return events

    def _scorer(self) -> Side | None:
        if self.ball.x > config.RIGHT_BORDER:
            return Side.A
        if self.ball.x < config.LEFT_BORDER:
            return Side.B
        return None

    def _run_ai(self) -> list[Event]:
        predictive = self.settings.ai is AIMode.PREDICTIVE
        if predictive:
            self._update_prediction()
        self._ai_countdown -= 1
        if self._ai_countdown > 0:
            return []
        self._ai_countdown = config.AI_REACTION_FRAMES
        events: list[Event] = []
        # B acts first, as the original did.
        for side in sorted(self.ai_sides, key=lambda s: s is Side.A):
            paddle = self.paddles[side]
            if predictive:
                moves = ai.predictive_moves(self.ball, paddle, self.heading, self.predicted_y)
            else:
                moves = ai.simple_moves(
                    self.ball, paddle, self.heading, advanced=self.settings.advanced
                )
                if self.settings.advanced:
                    events += self.change_strength(side, stronger=self.rng.randint(0, 1) == 1)
            for direction in moves:
                self.move(side, direction)
        return events

    def _update_prediction(self) -> None:
        ball = self.ball
        if abs(ball.x) >= config.PREDICTION_WINDOW or ball.dx == 0:
            return
        receiver = self.paddles[Side.B if ball.dx > 0 else Side.A]
        self.predicted_y = ai.predict_intercept_y(ball, receiver.face_x)
