
import json
import subprocess
from fractions import Fraction
from pathlib import Path

from rich.console import Console

from src.models import VideoMetadata


console = Console()

SUPPORTED_EXTENSIONS = {
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".webm",
    ".m4v",
}


class VideoLoader:

    def __init__(self, input_dir: Path):
        self.input_dir = input_dir

    def discover_videos(self) -> list[Path]:
        return sorted(
            path
            for path in self.input_dir.iterdir()
            if path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )

    def probe_video(self, path: Path) -> VideoMetadata:

        command = [
            "ffprobe",
            "-v", "error",
            "-show_streams",
            "-show_format",
            "-of", "json",
            str(path),
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
            timeout=30,
        )

        data = json.loads(result.stdout)

        video_stream = next(
            (
                stream
                for stream in data["streams"]
                if stream["codec_type"] == "video"
                and not stream.get(
                    "disposition", {}
                ).get("attached_pic", 0)
            ),
            None,
        )

        if video_stream is None:
            raise ValueError(f"No video stream: {path.name}")

        has_audio = any(
            stream["codec_type"] == "audio"
            for stream in data["streams"]
        )

        fps_value = video_stream.get("avg_frame_rate", "0/0")

        try:
            fps = float(Fraction(fps_value))
        except (ValueError, ZeroDivisionError):
            fps = 0.0

        duration = float(
            data["format"].get("duration")
            or video_stream.get("duration")
            or 0
        )

        if duration <= 0:
            raise ValueError("Invalid video duration")

        width = int(video_stream["width"])
        height = int(video_stream["height"])

        for side_data in video_stream.get("side_data_list", []):
            rotation = int(side_data.get("rotation", 0))
            if abs(rotation) % 180 == 90:
                width, height = height, width
                break

        return VideoMetadata(
            path=path,
            duration=duration,
            width=width,
            height=height,
            fps=fps,
            codec=video_stream.get("codec_name", "unknown"),
            has_audio=has_audio,
        )

    def load(self) -> list[VideoMetadata]:

        videos = []

        for path in self.discover_videos():
            try:
                metadata = self.probe_video(path)
                videos.append(metadata)

                console.print(
                    f"[green]OK[/green] {path.name}",
                    markup=True,
                )

            except (
                subprocess.SubprocessError,
                ValueError,
                KeyError,
                OSError,
            ) as error:
                console.print(
                    f"[red]ERROR[/red] {path.name}: {error}"
                )

        return videos
