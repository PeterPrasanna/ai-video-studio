
import subprocess
from pathlib import Path


class AudioEditor:

    def build_command(
        self,
        video_path: Path,
        music_path: Path,
        output_path: Path,
        duration: float,
        volume: float = 0.85,
        fade_in: float = 0.5,
        fade_out: float = 1.5,
    ) -> list[str]:

        if duration <= 0:
            raise ValueError("Invalid video duration")

        if not 0 <= volume <= 1:
            raise ValueError("Invalid audio volume")

        fade_in = min(
            max(0.0, fade_in),
            duration / 2,
        )

        fade_out = min(
            max(0.0, fade_out),
            duration / 2,
        )

        fade_out_start = duration - fade_out

        filters = [f"volume={volume}"]

        if fade_in > 0:
            filters.append(
                f"afade=t=in:st=0:d={fade_in}"
            )

        if fade_out > 0:
            filters.append(
                f"afade=t=out:"
                f"st={fade_out_start}:d={fade_out}"
            )

        return [
            "ffmpeg",
            "-hide_banner",
            "-loglevel", "error",
            "-y",

            "-i", str(video_path),

            "-stream_loop", "-1",
            "-i", str(music_path),

            "-map", "0:v:0",
            "-map", "1:a:0",

            "-c:v", "copy",

            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",

            "-af", ",".join(filters),

            "-t", f"{duration:.6f}",
            "-shortest",

            "-map_metadata", "-1",
            "-movflags", "+faststart",

            str(output_path),
        ]

    def add_music(
        self,
        video_path: Path,
        music_path: Path,
        duration: float,
        volume: float = 0.85,
    ) -> Path:

        if not video_path.is_file():
            raise FileNotFoundError(video_path)

        if not music_path.is_file():
            raise FileNotFoundError(music_path)

        temporary_output = video_path.with_name(
            f"{video_path.stem}.audio.tmp.mp4"
        )

        command = self.build_command(
            video_path=video_path,
            music_path=music_path,
            output_path=temporary_output,
            duration=duration,
            volume=volume,
        )

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

            if result.returncode != 0:
                raise RuntimeError(
                    f"Audio integration failed:\n"
                    f"{result.stderr}"
                )

            if (
                not temporary_output.exists()
                or temporary_output.stat().st_size == 0
            ):
                raise RuntimeError(
                    "Invalid audio output"
                )

            temporary_output.replace(video_path)

        finally:
            temporary_output.unlink(missing_ok=True)

        return video_path
