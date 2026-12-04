
import subprocess
from pathlib import Path

from rich.console import Console

from src.config import Settings


console = Console()


class VideoRenderer:

    def __init__(self, settings: Settings):
        self.settings = settings

    def create_concat_file(
        self,
        clips: list[Path],
    ) -> Path:

        concat_path = (
            self.settings.paths.temp
            / "concat.txt"
        )

        with concat_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            for clip in clips:

                path = clip.resolve().as_posix()
                path = path.replace("'", "'\\''")

                file.write(f"file '{path}'\n")

        return concat_path

    def render(
        self,
        clips: list[Path],
        filename: str = "food_montage.mp4",
    ) -> Path:

        if not clips:
            raise ValueError("No clips to render")

        for clip in clips:
            if not clip.is_file():
                raise FileNotFoundError(clip)

        concat_file = self.create_concat_file(clips)

        output_path = (
            self.settings.paths.output / filename
        )

        command = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "error",
            "-y",

            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),

            "-c", "copy",
            "-movflags", "+faststart",

            str(output_path),
        ]

        console.print(
            "[cyan]Assembling final video...[/cyan]"
        )

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"Rendering failed:\n{result.stderr}"
            )

        console.print(
            "[green]Rendering completed![/green]"
        )

        return output_path

    def cleanup(self, clips: list[Path]) -> None:

        for clip in clips:
            clip.unlink(missing_ok=True)

        concat_file = (
            self.settings.paths.temp / "concat.txt"
        )

        concat_file.unlink(missing_ok=True)
