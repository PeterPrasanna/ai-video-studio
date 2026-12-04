
from pathlib import Path

import pytest

from src.audio_editor import AudioEditor


def make_command(**kwargs):

    return AudioEditor().build_command(
        video_path=Path("video.mp4"),
        music_path=Path("music.mp3"),
        output_path=Path("output.mp4"),
        duration=30,
        **kwargs,
    )


def test_video_stream_copy():

    command = make_command()

    index = command.index("-c:v")

    assert command[index + 1] == "copy"


def test_audio_codec():

    command = make_command()

    index = command.index("-c:a")

    assert command[index + 1] == "aac"


def test_music_loop():

    command = make_command()

    assert "-stream_loop" in command


def test_audio_volume():

    command = make_command(volume=0.5)

    filters = command[command.index("-af") + 1]

    assert "volume=0.5" in filters


def test_audio_fade():

    command = make_command()

    filters = command[command.index("-af") + 1]

    assert "afade=t=in" in filters
    assert "afade=t=out" in filters


def test_invalid_volume():

    with pytest.raises(ValueError):
        make_command(volume=2)


def test_missing_video():

    with pytest.raises(FileNotFoundError):
        AudioEditor().add_music(
            video_path=Path("missing.mp4"),
            music_path=Path("music.mp3"),
            duration=30,
        )
