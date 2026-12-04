
import subprocess
from pathlib import Path

from rich.console import Console

from src.config import Settings
from src.models import VideoClip


console = Console()


class VideoEditor:

    def __init__(self, settings: Settings):
        self.settings = settings

    def build_video_filter(self) -> str:

        width = self.settings.video.width
        height = self.settings.video.height
        fps = self.settings.video.fps

        return (
            f"scale={width}:{height}:"
            "force_original_aspect_ratio=increase,"
            f"crop={width}:{height},"
            "setsar=1,"
            f"fps={fps},"
            "format=yuv420p"
        )

    def render_clip(
        self,
        clip: VideoClip,
        output_path: Path,
    ) -> Path:

        encoding = self.settings.encoding

        command = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "error",
            "-y",

            "-ss", f"{clip.start:.6f}",
            "-i", str(clip.source),

            "-t", f"{clip.duration:.6f}",

            "-map", "0:v:0",

            "-vf", self.build_video_filter(),

            "-an",

            "-c:v", "libx264",
            "-preset", encoding.preset,
            "-crf", str(encoding.crf),
            "-threads", str(encoding.threads),

            "-movflags", "+faststart",

            str(output_path),
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"FFmpeg failed for {clip.source.name}:\n"
                f"{result.stderr}"
            )

        return output_path

    def process(
        self,
        clips: list[VideoClip],
    ) -> list[Path]:

        if not clips:
            raise ValueError("No clips to process")

        output_files = []

        for index, clip in enumerate(clips, start=1):

            output_path = (
                self.settings.paths.temp
                / f"clip_{index:03d}.mp4"
            )

            console.print(
                f"[cyan]Processing clip "
                f"{index}/{len(clips)}[/cyan] "
                f"{clip.source.name} "
                f"({clip.duration:.2f}s)"
            )

            rendered = self.render_clip(
                clip,
                output_path,
            )

            output_files.append(rendered)

            console.print(
                f"[green]OK[/green] {rendered.name}"
            )

        return output_files
