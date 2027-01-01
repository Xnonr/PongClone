"""Fire-and-forget sound effects through the platform's command-line player."""

import platform
import shutil
import subprocess
from importlib import resources

from pongclone.game import Event

SOUNDS = {
    Event.PADDLE_A_HIT: "ButtonClickOn.mp3",
    Event.PADDLE_B_HIT: "ButtonClickOff.mp3",
    Event.POINT_SCORED: "AirPlaneDing.mp3",
}

PLAYERS = {"Darwin": ["afplay"], "Linux": ["mpg123", "-q"]}


def player_command(system: str | None = None) -> list[str] | None:
    """The player for this platform, or None when it has none installed."""
    command = PLAYERS.get(system or platform.system())
    if command is None or shutil.which(command[0]) is None:
        return None
    return command


def sound_path(name: str) -> str:
    return str(resources.files("pongclone").joinpath("assets", name))


class SoundPlayer:
    def __init__(self, command: list[str] | None = None) -> None:
        self.command = command if command is not None else player_command()

    def play(self, event: Event) -> None:
        name = SOUNDS.get(event)
        if name is None or self.command is None:
            return
        try:
            subprocess.Popen(  # noqa: S603 - fixed argv, no shell
                [*self.command, sound_path(name)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            self.command = None  # The player vanished; stay silent from now on.
