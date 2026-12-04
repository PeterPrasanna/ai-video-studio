
from time import perf_counter

from rich.console import Console
from rich.table import Table

from src.config import load_settings
from src.video_loader import VideoLoader
from src.analyzer import VideoAnalyzer
from src.quality_scorer import QualityScorer


console = Console()


def main() -> int:

    settings = load_settings()

    loader = VideoLoader(settings.paths.input)
    analyzer = VideoAnalyzer(settings.analysis)
    scorer = QualityScorer(settings.analysis)

    videos = loader.load()

    if not videos:
        console.print("[red]No videos found[/red]")
        return 1

    results = []
    start_time = perf_counter()

    for video in videos:

        console.print(
            f"[cyan]Analyzing {video.path.name}...[/cyan]"
        )

        frames = analyzer.analyze_video(video.path)

        console.print(
            f"Frames analyzed: {len(frames)}"
        )

        start = 0.0

        while start < video.duration:

            end = min(
                start + settings.clips.max_duration,
                video.duration,
            )

            if end - start < settings.clips.min_duration:
                break

            result = scorer.score_clip(
                video.path,
                start,
                end,
                frames,
            )

            results.append(result)

            start = end

    results.sort(
        key=lambda item: item.score,
        reverse=True,
    )

    table = Table(title="Video Quality Analysis")

    table.add_column("Source")
    table.add_column("Start")
    table.add_column("End")
    table.add_column("Sharpness")
    table.add_column("Brightness")
    table.add_column("Contrast")
    table.add_column("Blur")
    table.add_column("Score")
    table.add_column("Status")

    for result in results:

        accepted = (
            result.score
            >= settings.analysis.min_quality_score
        )

        color = "green" if accepted else "red"

        table.add_row(
            result.source.name,
            f"{result.start:.2f}s",
            f"{result.end:.2f}s",
            f"{result.sharpness:.1f}",
            f"{result.brightness:.1f}",
            f"{result.contrast:.1f}",
            f"{result.blur_ratio * 100:.0f}%",
            f"[{color}]{result.score:.2f}[/{color}]",
            "[green]KEEP[/green]"
            if accepted
            else "[red]REJECT[/red]",
        )

    console.print(table)

    elapsed = perf_counter() - start_time

    accepted_duration = sum(
        result.duration
        for result in results
        if result.score
        >= settings.analysis.min_quality_score
    )

    console.print(
        f"Analyzed clips: {len(results)}"
    )

    console.print(
        f"Accepted duration: {accepted_duration:.2f}s"
    )

    console.print(
        f"Analysis time: {elapsed:.2f}s"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
