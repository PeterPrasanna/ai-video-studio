
import argparse

from src.config import Settings
from src.profile_manager import ProfileManager


ASPECT_RATIOS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def positive_duration(value: str) -> int:
    try:
        duration = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "Duration must be an integer"
        )

    if duration <= 0:
        raise argparse.ArgumentTypeError(
            "Duration must be greater than zero"
        )

    return duration


def parse_args(
    args: list[str] | None = None,
) -> argparse.Namespace:

    manager = ProfileManager()

    parser = argparse.ArgumentParser(
        prog="AI Video Studio",
        description=(
            "Local automated video editing studio"
        ),
    )

    parser.add_argument(
        "--category",
        type=str,
        choices=manager.available_profiles(),
        default=None,
        help="Video editing category",
    )

    parser.add_argument(
        "--duration",
        type=positive_duration,
        default=None,
        help="Target duration in seconds",
    )

    parser.add_argument(
        "--format",
        choices=list(ASPECT_RATIOS),
        default=None,
        help="Output video aspect ratio",
    )

    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List available editing categories",
    )

    parser.add_argument(
        "--cpu",
        action="store_true",
        help="Disable hardware acceleration",
    )

    parser.add_argument(
        "--name",
        type=str,
        default=None,
        help="Custom output video filename",
    )

    music_group = parser.add_mutually_exclusive_group()

    music_group.add_argument(
        "--music",
        type=str,
        default=None,
        help="Automatic music selection or audio file path",
    )

    music_group.add_argument(
        "--no-music",
        action="store_true",
        help="Disable background music",
    )

    parser.add_argument(
        "--volume",
        type=audio_volume,
        default=None,
        help="Music volume between 0 and 1",
    )

    parsed_args = parser.parse_args(args)

    if parsed_args.music is None and not parsed_args.no_music:
        parsed_args.music = "auto"

    return parsed_args

def build_output_filename(
    name: str | None,
    category: str,
) -> str:

    if name is None:
        return f"{category}_montage.mp4"

    name = name.strip()

    if name.lower().endswith(".mp4"):
        name = name[:-4]

    if not name or name.endswith((".", " ")):
        raise ValueError("Invalid video filename")

    if any(c in name for c in '<>:"/\\|?*'):
        raise ValueError("Filename contains invalid characters")

    if any(ord(c) < 32 for c in name):
        raise ValueError("Filename contains invalid characters")

    reserved = {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in "123456789¹²³"),
        *(f"LPT{i}" for i in "123456789¹²³"),
    }

    if name.split(".")[0].rstrip().upper() in reserved:
        raise ValueError("Reserved Windows filename")

    return f"{name}.mp4"

def apply_cli_settings(
    settings: Settings,
    args: argparse.Namespace,
) -> Settings:

    settings = settings.model_copy(deep=True)

    if args.category is not None:
        settings.video.style = args.category

    if args.duration is not None:
        settings.video.duration = args.duration

    if args.format is not None:
        width, height = ASPECT_RATIOS[args.format]

        settings.video.width = width
        settings.video.height = height

    if args.cpu:
        settings.encoding.hardware_acceleration = False

    return settings

def audio_volume(value: str) -> float:

    try:
        volume = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "Volume must be a number"
        )

    if not 0 <= volume <= 1:
        raise argparse.ArgumentTypeError(
            "Volume must be between 0 and 1"
        )

    return volume