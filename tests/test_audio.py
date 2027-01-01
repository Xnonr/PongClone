from pathlib import Path

import pytest

from pongclone import audio
from pongclone.game import Event


def test_every_sound_ships_in_the_package() -> None:
    for name in audio.SOUNDS.values():
        assert Path(audio.sound_path(name)).is_file()


def test_no_player_on_windows() -> None:
    assert audio.player_command("Windows") is None


def test_missing_player_is_silent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(audio.shutil, "which", lambda _name: None)
    assert audio.player_command("Linux") is None


def test_linux_uses_mpg123(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(audio.shutil, "which", lambda name: f"/usr/bin/{name}")
    assert audio.player_command("Linux") == ["mpg123", "-q"]


def test_play_starts_background_process(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(audio.subprocess, "Popen", lambda argv, **_kw: calls.append(argv))
    audio.SoundPlayer(["afplay"]).play(Event.POINT_SCORED)
    assert calls == [["afplay", audio.sound_path("AirPlaneDing.mp3")]]


def test_play_survives_a_vanished_player(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*_args: object, **_kw: object) -> None:
        raise FileNotFoundError

    monkeypatch.setattr(audio.subprocess, "Popen", boom)
    player = audio.SoundPlayer(["afplay"])
    player.play(Event.PADDLE_A_HIT)
    assert player.command is None
