
import pytest

from src.config import load_settings
from src.cli import (
    parse_args,
    apply_cli_settings,
    build_output_filename,
)


# CLI arguments

def test_default_arguments():
    args = parse_args([])

    assert args.category is None
    assert args.duration is None
    assert args.format is None
    assert args.name is None


def test_category_argument():
    args = parse_args(["--category", "travel"])

    assert args.category == "travel"


def test_duration_argument():
    args = parse_args(["--duration", "60"])

    assert args.duration == 60


def test_invalid_duration():
    with pytest.raises(SystemExit):
        parse_args(["--duration", "-10"])


def test_invalid_category():
    with pytest.raises(SystemExit):
        parse_args(["--category", "unknown"])


@pytest.mark.parametrize(
    "aspect_ratio,width,height",
    [
        ("9:16", 1080, 1920),
        ("16:9", 1920, 1080),
        ("1:1", 1080, 1080),
        ("4:5", 1080, 1350),
    ],
)
def test_aspect_ratio(aspect_ratio, width, height):
    settings = load_settings()

    args = parse_args(["--format", aspect_ratio])

    updated = apply_cli_settings(settings, args)

    assert updated.video.width == width
    assert updated.video.height == height


def test_cpu_override():
    settings = load_settings()
    settings.encoding.hardware_acceleration = True

    args = parse_args(["--cpu"])

    updated = apply_cli_settings(settings, args)

    assert updated.encoding.hardware_acceleration is False


def test_list_categories():
    args = parse_args(["--list-categories"])

    assert args.list_categories is True


def test_settings_are_not_modified():
    settings = load_settings()
    original_duration = settings.video.duration

    args = parse_args(["--duration", "90"])

    updated = apply_cli_settings(settings, args)

    assert updated.video.duration == 90
    assert settings.video.duration == original_duration


# Custom output filename

def test_name_argument():
    args = parse_args(["--name", "Bangkok 2026"])

    assert args.name == "Bangkok 2026"


def test_custom_filename():
    assert build_output_filename(
        "Bangkok", "travel"
    ) == "Bangkok.mp4"


def test_filename_with_extension():
    assert build_output_filename(
        "Bangkok.mp4", "travel"
    ) == "Bangkok.mp4"


def test_default_filename():
    assert build_output_filename(
        None, "travel"
    ) == "travel_montage.mp4"


def test_filename_with_spaces():
    assert build_output_filename(
        "Thailand Trip 2026", "travel"
    ) == "Thailand Trip 2026.mp4"


def test_invalid_filename():
    with pytest.raises(ValueError):
        build_output_filename("travel/test", "travel")


def test_empty_filename():
    with pytest.raises(ValueError):
        build_output_filename("", "travel")


def test_reserved_filename():
    with pytest.raises(ValueError):
        build_output_filename("CON", "travel")


def test_default_music():
    args = parse_args([])
    assert args.music == "auto"


def test_manual_music():
    args = parse_args(["--music", "summer.mp3"])
    assert args.music == "summer.mp3"


def test_no_music():
    args = parse_args(["--no-music"])
    assert args.no_music is True


def test_music_volume():
    args = parse_args(["--volume", "0.5"])
    assert args.volume == 0.5


def test_invalid_music_volume():
    with pytest.raises(SystemExit):
        parse_args(["--volume", "1.5"])


def test_conflicting_music_arguments():
    with pytest.raises(SystemExit):
        parse_args([
            "--music", "auto",
            "--no-music",
        ])