
from time import perf_counter

from rich.console import Console
from rich.table import Table

from src.config import load_settings
from src.music_loader import MusicLoader
from src.beat_detector import BeatDetector


console = Console()


def main() -> int:

    settings = load_settings()

    loader = MusicLoader(settings.paths.music)
    detector = BeatDetector()

    tracks = loader.load(settings.video.style)

    if not tracks:
        console.print(
            "[yellow]No music found[/yellow]"
        )
        return 0

    table = Table(title="Music Analysis")

    table.add_column("File", style="cyan")
    table.add_column("Duration")
    table.add_column("BPM")
    table.add_column("Beats")
    table.add_column("Beat interval")
    table.add_column("Analysis time")

    for track in tracks:

        start_time = perf_counter()

        analysis = detector.analyze(track.path)

        elapsed = perf_counter() - start_time

        table.add_row(
            track.path.name,
            f"{analysis.duration:.2f}s",
            f"{analysis.bpm:.2f}",
            str(analysis.beat_count),
            f"{analysis.beat_interval:.3f}s",
            f"{elapsed:.2f}s",
        )

    console.print(table)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
