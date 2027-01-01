"""Turtle graphics: the window, the court, the HUD, and the start-up dialogs."""

import turtle
from typing import Final

from pongclone import config
from pongclone.game import Game
from pongclone.model import AIMode, GameMode, Settings, Side

TITLE: Final = "Pong Clone by Maxence Brette"
BIG_FONT: Final = ("Courier", 24, "normal")
SMALL_FONT: Final = ("Courier", 10, "normal")
PAUSE_FONT: Final = ("Courier", 50, "normal")
STRENGTH_COLOURS: Final = {0.5: "green", 1.0: "yellow", 2.0: "red"}
# A turtle square is 20 units per stretch unit.
UNIT: Final = 20.0


def make_shape(
    stretch_h: float, stretch_w: float, colour: str, x: float, y: float
) -> turtle.Turtle:
    t = turtle.Turtle()
    t.speed(0)
    t.shape("square")
    t.shapesize(stretch_wid=stretch_h, stretch_len=stretch_w)
    t.color(colour)
    t.penup()
    t.goto(x, y)
    return t


def make_text(
    x: float, y: float, text: str, align: str, font: tuple[str, int, str]
) -> turtle.Turtle:
    t = turtle.Turtle()
    t.speed(0)
    t.color("white")
    t.penup()
    t.hideturtle()
    t.goto(x, y)
    t.write(text, align=align, font=font)
    return t


def open_window() -> turtle._Screen:
    screen = turtle.Screen()
    screen.title(TITLE)
    screen.bgcolor("black")
    screen.setup(1.0, 1.0, startx=0, starty=0)
    screen.tracer(0)
    _centre_canvas(screen)
    return screen


def _centre_canvas(screen: turtle._Screen) -> None:
    """Centre (0, 0) in the window.

    Turtle keeps a 400x300 scroll region; with a larger window, Tk 9 anchors it at the
    top-left, so the court's centre lands near the window's corner and the left and top
    of the court are cut off. Sizing the scroll region to the window re-centres it.
    """
    canvas = screen.getcanvas()
    canvas.winfo_toplevel().update_idletasks()
    width, height = screen.window_width(), screen.window_height()
    screen.screensize(width, height)
    canvas.config(scrollregion=(-width // 2, -height // 2, width // 2, height // 2))
    canvas.xview_moveto(0)
    canvas.yview_moveto(0)


def _ask(
    screen: turtle._Screen, prompt: str, title: str, question: str, default: int, top: int
) -> int:
    label = make_text(0, 0, prompt, "center", BIG_FONT)
    answer = screen.numinput(title, question, default, minval=0, maxval=top)
    label.clear()
    return default if answer is None else int(answer)


def ask_settings(screen: turtle._Screen) -> Settings:
    players = _ask(
        screen,
        'How many players?\nPress: "0", "1" or "2"',
        "PlayerCountSelection",
        "How many players? ",
        1,
        2,
    )
    mode = _ask(
        screen,
        'Which Game Mode: Classic or Advanced\nPress: "0" or "1"',
        "GameModeSelection",
        "Which Game Mode: Classic or Advanced?",
        0,
        1,
    )
    ai_mode = _ask(
        screen,
        'Which AI Mode: Simple or Predictive\nPress: "0" or "1"',
        "AIModeSelection",
        "Which AI Mode: Simple or Predictive?",
        0,
        1,
    )
    return Settings(players=players, mode=GameMode(mode), ai=AIMode(ai_mode))


def draw_court() -> None:
    width = (config.RIGHT_BORDER - config.LEFT_BORDER) / UNIT
    height = (config.TOP_BORDER - config.BOTTOM_BORDER) / UNIT
    make_shape(height, width, "blue", 0, 0)
    make_shape(height + 5, 0.1, "white", 0, 0)  # Net.
    make_shape(0.1, width / 2 + 2.5, "white", 0, 0)  # Centre service line.
    for service_x in (-350.0, 350.0):  # Service lines.
        make_shape(22.5, 0.1, "white", service_x, 0)
    for x in (config.LEFT_BORDER, config.RIGHT_BORDER):  # Baselines.
        make_shape(height, 0.1, "white", x, 0)
    for y in (-225, 225, config.BOTTOM_BORDER, config.TOP_BORDER):  # Sidelines.
        make_shape(0.1, width, "white", 0, y)


class Renderer:
    def __init__(self, game: Game) -> None:
        self.game = game
        draw_court()
        paddle_h = 2 * config.PADDLE_HALF_HEIGHT / UNIT
        paddle_w = 2 * config.PADDLE_HALF_WIDTH / UNIT
        self.paddles = {
            side: make_shape(paddle_h, paddle_w, "orange", p.x, p.y)
            for side, p in game.paddles.items()
        }
        self.ball = make_shape(1, 1, "yellow", game.ball.x, game.ball.y)
        self.scoreboard = make_text(0, 310, game.scoreboard_text(), "center", BIG_FONT)
        self.pause_message: turtle.Turtle | None = None
        self.strength_bars: dict[Side, turtle.Turtle] = {}
        self.strength_labels: dict[Side, turtle.Turtle] = {}
        self._draw_hints()
        if game.settings.advanced:
            self.refresh_strength()

    def _draw_hints(self) -> None:
        settings = self.game.settings
        a_human, b_human = settings.is_human(Side.A), settings.is_human(Side.B)
        if a_human:
            make_text(-200, 330, 'Up: "w" | Down: "s"\t\t       ', "right", SMALL_FONT)
        if b_human:
            make_text(200, 330, 'Up: "\u2191" | Down: "\u2193"', "left", SMALL_FONT)
        if settings.advanced and a_human:
            make_text(
                -200,
                310,
                'Left: "a" | Right: "d"\nStronger Swing: "r" | Weaker Swing: "f"',
                "right",
                SMALL_FONT,
            )
        if settings.advanced and b_human:
            make_text(
                200,
                310,
                'Left: "\u2190" | Right: "\u2192"\nStronger Swing: "o" | Weaker Swing: "l"',
                "left",
                SMALL_FONT,
            )
        make_text(0, -325, '  To exit the game press: "q"', "left", SMALL_FONT)
        make_text(0, -325, 'To pause the game press: "p"  ', "right", SMALL_FONT)

    def refresh_strength(self) -> None:
        for side, (bar_x, text_x, align) in {
            Side.A: (-610.0, -590.0, "left"),
            Side.B: (610.0, 590.0, "right"),
        }.items():
            strength = self.game.paddles[side].strength
            if old := self.strength_bars.get(side):
                old.reset()
                old.hideturtle()
            if label := self.strength_labels.get(side):
                label.clear()
            colour = STRENGTH_COLOURS.get(strength, "yellow")
            self.strength_bars[side] = make_shape(strength, 1, colour, bar_x, 325)
            self.strength_labels[side] = make_text(
                text_x, 315, f"Paddle {side.value}\nSwing Strength: {strength}", align, SMALL_FONT
            )

    def refresh_scoreboard(self) -> None:
        self.scoreboard.clear()
        self.scoreboard.write(self.game.scoreboard_text(), align="center", font=BIG_FONT)

    def refresh_pause(self) -> None:
        if self.game.paused and self.pause_message is None:
            self.pause_message = make_text(0, 0, "  GAME  PAUSED", "center", PAUSE_FONT)
        elif not self.game.paused and self.pause_message is not None:
            self.pause_message.clear()
            self.pause_message = None

    def sync(self) -> None:
        for side, paddle in self.game.paddles.items():
            self.paddles[side].goto(paddle.x, paddle.y)
        self.ball.goto(self.game.ball.x, self.game.ball.y)
