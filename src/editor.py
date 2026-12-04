
import subprocess
from pathlib import Path
from time import perf_counter

from rich.console import Console

from src.config import Settings
from src.models import VideoClip


console = Console()


class VideoEditor:

    def __init__(self, settings: Settings):
        self.settings = settings
        self.use_hardware = (
            settings.encoding.hardware_acceleration
        )

    @property
    def encoder(self) -> str:
        if self.use_hardware:
            return self.settings.encoding.hardware_codec

        return self.settings.encoding.codec

    def build_video_filter(self) -> str:
        video = self.settings.video

        pixel_format = (
            "nv12" if self.use_hardware else "yuv420p"
        )

        return (
            f"scale={video.width}:{video.height}:"
            "force_original_aspect_ratio=increase,"
            f"crop={video.width}:{video.height},"
            "setsar=1,"
            f"fps={video.fps},"
            f"format={pixel_format}"
        )

    def build_encoding_args(self) -> list[str]:
        encoding = self.settings.encoding

        if self.use_hardware:
            return [
                "-c:v", encoding.hardware_codec,
                "-global_quality",
                str(encoding.hardware_quality),
            ]

        return [
            "-c:v", encoding.codec,
            "-preset", encoding.preset,
            "-crf", str(encoding.crf),
            "-threads", str(encoding.threads),
        ]

    def build_command(
        self,
        clip: VideoClip,
        output_path: Path,
    ) -> list[str]:

        return [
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
            "-map_metadata", "-1",

            *self.build_encoding_args(),

            "-movflags", "+faststart",

            str(output_path),
        ]

    def render_clip(
        self,
        clip: VideoClip,
        output_path: Path,
    ) -> Path:

        command = self.build_command(
            clip,
            output_path,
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
                f"FFmpeg encoding failed "
                f"({self.encoder}):\n"
                f"{result.stderr}"
            )

        if (
            not output_path.exists()
            or output_path.stat().st_size == 0
        ):
            raise RuntimeError(
                "FFmpeg produced an invalid output"
            )

        return output_path

    def cleanup_partial_clips(self):
        for path in self.settings.paths.temp.glob(
            "clip_*.mp4"
        ):
            path.unlink(missing_ok=True)

    def process_clips(
        self,
        clips: list[VideoClip],
    ) -> list[Path]:

        rendered = []

        for index, clip in enumerate(clips, start=1):

            output_path = (
                self.settings.paths.temp
                / f"clip_{index:03d}.mp4"
            )

            console.print(
                f"Processing clip {index}/{len(clips)} "
                f"{clip.source.name} "
                f"({clip.duration:.2f}s)"
            )

            start_time = perf_counter()

            self.render_clip(clip, output_path)

            elapsed = perf_counter() - start_time

            console.print(
                f"[green]OK[/green] "
                f"{output_path.name} "
                f"({elapsed:.2f}s)"
            )

            rendered.append(output_path)

        return rendered

    def process(
        self,
        clips: list[VideoClip],
    ) -> list[Path]:

        if not clips:
            raise ValueError("No clips to process")

        self.cleanup_partial_clips()

        console.print(
            f"[cyan]Encoder: {self.encoder}[/cyan]"
        )

        try:
            return self.process_clips(clips)

        except RuntimeError as error:

            if (
                not self.use_hardware
                or not self.settings.encoding.fallback_to_cpu
            ):
                raise

            console.print(
                "[yellow]Hardware encoding failed.[/yellow]"
            )

            console.print(str(error), markup=False)

            console.print(
                "[yellow]Restarting all clips with CPU..."
                "[/yellow]"
            )

            self.cleanup_partial_clips()

            self.use_hardware = False

            console.print(
                f"[cyan]Encoder: {self.encoder}[/cyan]"
            )

            return self.process_clips(clips)
