
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from time import perf_counter
from pathlib import Path

from src.music_loader import MusicLoader
from src.beat_detector import BeatDetector
from src.music_selector import MusicSelector
from src.audio_editor import AudioEditor
from src.config import load_settings
from src.video_loader import VideoLoader
from src.clip_selector import ClipSelector
from src.editor import VideoEditor
from src.renderer import VideoRenderer
from src.analyzer import VideoAnalyzer
from src.quality_scorer import QualityScorer
from src.smart_selector import SmartSelector
from src.cli import (
    parse_args,
    apply_cli_settings,
    build_output_filename,
)
from src.profile_manager import ProfileManager


console = Console()


def main() -> int:

    
    args = parse_args()

    profile_manager = ProfileManager()

    if args.list_categories:
        console.print("[bold]Available categories[/bold]")

        for category in profile_manager.available_profiles():
            profile = profile_manager.load(category)

            console.print(
                f"[cyan]{category}[/cyan] "
                f"- {profile.description}"
            )

        return 0

    settings = load_settings()

    settings = apply_cli_settings(settings, args)

    profile = profile_manager.load(settings.video.style)

    settings.clips = profile.clips.model_copy(deep=True)

    try:
        filename = build_output_filename(
            args.name,
            settings.video.style,
        )
    except ValueError as error:
        console.print(f"[red]{error}[/red]")
        return 1

    console.print(
        f"[cyan]Output filename:[/cyan] {filename}"
    )

    console.print(
        f"[cyan]Category:[/cyan] {profile.name}"
    )

    console.print(
        f"[cyan]Target duration:[/cyan] "
        f"{settings.video.duration}s"
    )

    console.print(
        f"[cyan]Resolution:[/cyan] "
        f"{settings.video.width}x{settings.video.height}"
    )

    console.print(
        f"[cyan]Clip duration:[/cyan] "
        f"{settings.clips.min_duration}s - "
        f"{settings.clips.max_duration}s"
    )


    console.print(
        Panel.fit(
            f"[bold cyan]{settings.project.name}[/bold cyan]\n"
            f"Version: {settings.project.version}\n"
            "Local AI Video Editor",
            border_style="cyan",
        )
    )

    loader = VideoLoader(settings.paths.input)
    videos = loader.load()

    if not videos:
        console.print(
            "[red]No valid videos found in input/[/red]"
        )
        return 1

    table = Table(title="Detected Videos")

    table.add_column("File", style="cyan")
    table.add_column("Duration", justify="right")
    table.add_column("Resolution")
    table.add_column("FPS")
    table.add_column("Codec")
    table.add_column("Audio")
    table.add_column("Orientation")

    for video in videos:
        table.add_row(
            video.path.name,
            f"{video.duration:.2f}s",
            video.resolution,
            f"{video.fps:.2f}",
            video.codec,
            "Yes" if video.has_audio else "No",
            "Vertical" if video.is_vertical else "Horizontal",
        )

    console.print(table)

    total_duration = sum(
        video.duration for video in videos
    )

    console.print(
        f"\n[green]Videos loaded: {len(videos)}[/green]"
    )

    console.print(
        f"Total duration: {total_duration:.2f}s"
    )

    console.print(
        f"Target duration: {settings.video.duration}s"
    )


    # Select clips
    console.rule("[bold cyan]Clip Selection")

    selector = ClipSelector(
        target_duration=settings.video.duration,
        min_duration=settings.clips.min_duration,
        max_duration=settings.clips.max_duration,
    )

    
    if settings.features.smart_selection:

        console.rule("[bold cyan]Smart Analysis")

        analyzer = VideoAnalyzer(settings.analysis)
        scorer = QualityScorer(settings.analysis)

        candidates = []

        for video in videos:

            console.print(
                f"[cyan]Analyzing {video.path.name}[/cyan]"
            )

            frames = analyzer.analyze_video(video.path)

            start = 0.0

            while start < video.duration:

                end = min(
                    start + settings.clips.max_duration,
                    video.duration,
                )

                if end - start < settings.clips.min_duration:
                    break

                analysis = scorer.score_clip(
                    video.path,
                    start,
                    end,
                    frames,
                )

                candidates.append(analysis)

                start = end

        smart_selector = SmartSelector(settings)

        clips = smart_selector.select(candidates)

        console.print(
            f"Candidates analyzed: {len(candidates)}"
        )

        console.print(
            f"Smart clips selected: {len(clips)}"
        )

    else:

        clips = selector.select(videos)


    if not clips:
        console.print("[red]No clips selected[/red]")
        return 1

    clip_table = Table(title="Selected Clips")

    clip_table.add_column("#", justify="right")
    clip_table.add_column("Source", style="cyan")
    clip_table.add_column("Start")
    clip_table.add_column("End")
    clip_table.add_column("Duration")
    clip_table.add_column("Score")

    for index, clip in enumerate(clips, start=1):

        clip_table.add_row(
            str(index),
            clip.source.name,
            f"{clip.start:.2f}s",
            f"{clip.end:.2f}s",
            f"{clip.duration:.2f}s",
            f"{clip.score:.2f}",
        )

    console.print(clip_table)

    selected_duration = sum(
        clip.duration for clip in clips
    )

    console.print(
        f"\n[green]Clips selected: {len(clips)}[/green]"
    )

    console.print(
        f"Selected duration: {selected_duration:.2f}s"
    )

    if selected_duration < settings.video.duration - 0.01:
        console.print(
            "[yellow]Not enough footage "
            "to reach target duration[/yellow]"
        )
    else:
        console.print(
            "[green]Target duration reached![/green]"
        )


    # Music selection
    selected_music = None
    music_analysis = None

    music_volume = (
        args.volume
        if args.volume is not None
        else profile.music.volume
    )

    if not args.no_music:

        console.rule("[bold cyan]Music Selection")

        music_loader = MusicLoader(settings.paths.music)

        if args.music == "auto":

            tracks = music_loader.load(
                settings.video.style
            )

            music_selector = MusicSelector(
                detector=BeatDetector(),
                profile=profile.music,
                target_duration=selected_duration,
            )

            selection = music_selector.select(tracks)

            if selection is not None:
                selected_music = selection.track.path
                music_analysis = selection.analysis

        else:

            selected_music = Path(args.music)

            try:
                music_loader.probe_music(selected_music)
            except Exception as error:
                console.print(
                    f"Invalid music file: {error}",
                    style="red",
                    markup=False,
                )
                return 1

        if selected_music is not None:

            console.print(
                f"Selected music: {selected_music.name}",
                style="green",
                markup=False,
            )

            if music_analysis is not None:
                console.print(
                    f"BPM: {music_analysis.bpm:.2f}"
                )

            console.print(
                f"Volume: {music_volume * 100:.0f}%"
            )

        else:
            console.print(
                "[yellow]No suitable music found. "
                "Continuing without music.[/yellow]"
            )

    # Video editing
    console.rule("[bold cyan]Video Editing")

    start_time = perf_counter()

    editor = VideoEditor(settings)
    renderer = VideoRenderer(settings)

    try:

        rendered_clips = editor.process(clips)

        # Final rendering
        console.rule("[bold cyan]Final Rendering")

        output_path = renderer.render(
            rendered_clips,
            filename=filename,
        )

        # Audio integration
        if selected_music is not None:

            console.rule("[bold cyan]Audio Integration")

            audio_editor = AudioEditor()

            video_metadata = loader.probe_video(
                output_path
            )

            output_path = audio_editor.add_music(
                video_path=output_path,
                music_path=selected_music,
                duration=video_metadata.duration,
                volume=music_volume,
            )

            console.print(
                "[green]Music successfully added[/green]"
            )

        # Validate the final video
        metadata = loader.probe_video(output_path)

        elapsed = perf_counter() - start_time

        file_size = (
            output_path.stat().st_size
            / (1024 * 1024)
        )

        summary = Table(title="Export Summary")

        summary.add_column("Property")
        summary.add_column("Value", style="green")

        summary.add_row(
            "Category",
            profile.name,
        )

        summary.add_row(
            "Encoder",
            editor.encoder,
        )

        summary.add_row(
            "File",
            output_path.name,
        )

        summary.add_row(
            "Duration",
            f"{metadata.duration:.2f}s",
        )

        summary.add_row(
            "Resolution",
            metadata.resolution,
        )

        summary.add_row(
            "FPS",
            f"{metadata.fps:.2f}",
        )

        summary.add_row(
            "Codec",
            metadata.codec,
        )

        summary.add_row(
            "File size",
            f"{file_size:.2f} MB",
        )

        summary.add_row(
            "Processing time",
            f"{elapsed:.2f}s",
        )

        summary.add_row(
            "Music",
            selected_music.name
            if selected_music is not None
            else "None",
        )

        summary.add_row(
            "Audio",
            "Yes" if metadata.has_audio else "No",
        )

        summary.add_row(
            "BPM",
            f"{music_analysis.bpm:.2f}"
            if music_analysis is not None
            else "N/A",
        )

        console.print(summary)

        if abs(
            metadata.duration - selected_duration
        ) > 0.5:
            console.print(
                "[yellow]Warning: unexpected "
                "output duration[/yellow]"
            )

        renderer.cleanup(rendered_clips)

        console.print(
            Panel.fit(
                "[bold green]Video successfully created!"
                "[/bold green]\n\n"
                f"{output_path}",
                border_style="green",
            )
        )

    except Exception as error:

        console.print(
            f"[red]Processing failed: {error}[/red]"
        )

        return 1


    return 0


if __name__ == "__main__":
    raise SystemExit(main())
