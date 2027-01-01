"""Entry point: dialogs, key bindings and the main loop."""

import turtle
from collections.abc import Callable

from pongclone.audio import SoundPlayer
from pongclone.game import Event, Game
from pongclone.model import Direction, Side
from pongclone.render import Renderer, ask_settings, open_window

MOVE_KEYS = {
    Side.A: {"w": Direction.UP, "s": Direction.DOWN, "a": Direction.LEFT, "d": Direction.RIGHT},
    Side.B: {
        "Up": Direction.UP,
        "Down": Direction.DOWN,
        "Left": Direction.LEFT,
        "Right": Direction.RIGHT,
    },
}
STRENGTH_KEYS = {Side.A: ("r", "f"), Side.B: ("o", "l")}


class App:
    def __init__(self) -> None:
        self.screen = open_window()
        self.game = Game(ask_settings(self.screen))
        self.renderer = Renderer(self.game)
        self.sounds = SoundPlayer()
        self._bind_keys()

    def _bind_keys(self) -> None:
        screen, game = self.screen, self.game
        screen.listen()
        for side in Side:
            if not game.settings.is_human(side):
                continue
            for key, direction in MOVE_KEYS[side].items():
                if direction.is_vertical or game.settings.advanced:
                    screen.onkeypress(self._mover(side, direction), key)
            if game.settings.advanced:
                stronger, weaker = STRENGTH_KEYS[side]
                screen.onkeypress(self._strength(side, stronger=True), stronger)
                screen.onkeypress(self._strength(side, stronger=False), weaker)
        screen.onkeypress(self._toggle_pause, "p")
        screen.onkeypress(game.quit, "q")

    def _mover(self, side: Side, direction: Direction) -> Callable[[], None]:
        return lambda: self.game.move(side, direction)

    def _strength(self, side: Side, *, stronger: bool) -> Callable[[], None]:
        return lambda: self.handle(self.game.change_strength(side, stronger=stronger))

    def _toggle_pause(self) -> None:
        self.game.toggle_pause()
        self.renderer.refresh_pause()

    def handle(self, events: list[Event]) -> None:
        for event in events:
            self.sounds.play(event)
        if Event.POINT_SCORED in events:
            self.renderer.refresh_scoreboard()
        if Event.STRENGTH_CHANGED in events:
            self.renderer.refresh_strength()

    def run(self) -> None:
        while self.game.running:
            self.handle(self.game.tick())
            self.renderer.sync()
            self.screen.update()


def main() -> None:
    App().run()
    turtle.done()
