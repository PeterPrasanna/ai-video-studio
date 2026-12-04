
import json
import subprocess
from pathlib import Path

from rich.console import Console

from src.models import MusicMetadata


console = Console()


class MusicLoader:

    SUPPORTED_EXTENSIONS = {
        ".mp3",
        ".wav",
        ".m4a",
        ".flac",
        ".ogg",
        ".aac",
    }

    def __init__(self, music_dir: Path):
        self.music_dir = music_dir

    def discover_music(
        self,
        category: str | None = None,
    ) -> list[Path]:

        directory = (
            self.music_dir / category
            if category
            else self.music_dir
        )

        if not directory.exists():
            return []

        return sorted(
            path
            for path in directory.rglob("*")
            if path.is_file()
            and path.suffix.lower()
            in self.SUPPORTED_EXTENSIONS
        )

    def probe_music(self, path: Path) -> MusicMetadata:

        command = [
            "ffprobe",
            "-v", "error",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            str(path),
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )

        data = json.loads(result.stdout)

        audio_stream = next(
            (
                stream
                for stream in data.get("streams", [])
                if stream.get("codec_type") == "audio"
            ),
            None,
        )

        if audio_stream is None:
            raise ValueError(f"No audio stream: {path}")

        duration = float(
            data.get("format", {}).get("duration")
            or audio_stream.get("duration")
            or 0
        )

        if duration <= 0:
            raise ValueError(f"Invalid audio duration: {path}")

        return MusicMetadata(
            path=path,
            duration=duration,
            sample_rate=int(
                audio_stream["sample_rate"]
            ),
            channels=int(
                audio_stream["channels"]
            ),
        )

    def load(
        self,
        category: str | None = None,
    ) -> list[MusicMetadata]:

        tracks = []

        for path in self.discover_music(category):

            try:
                metadata = self.probe_music(path)
                tracks.append(metadata)

                console.print(
                    f"[green]OK[/green] "
                    f"{path.name} "
                    f"({metadata.duration:.2f}s)"
                )

            except Exception as error:
                console.print(
                    f"[yellow]Skipping {path.name}: "
                    f"{error}[/yellow]"
                )

        return tracks
