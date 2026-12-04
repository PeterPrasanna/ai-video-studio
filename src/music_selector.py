
from rich.console import Console

from src.models import MusicMetadata, MusicSelection
from src.beat_detector import BeatDetector
from src.profile_manager import MusicProfile


console = Console()


class MusicSelector:

    def __init__(
        self,
        detector: BeatDetector,
        profile: MusicProfile,
        target_duration: float,
    ):
        self.detector = detector
        self.profile = profile
        self.target_duration = target_duration

    def tempo_score(self, bpm: float) -> float:

        if bpm <= 0:
            return 0.0

        minimum = self.profile.min_bpm
        maximum = self.profile.max_bpm

        if minimum <= bpm <= maximum:
            return 100.0

        distance = min(
            abs(bpm - minimum),
            abs(bpm - maximum),
        )

        return max(0.0, 100.0 - distance * 3)

    def duration_score(self, duration: float) -> float:

        return min(
            100.0,
            max(
                0.0,
                duration / self.target_duration * 100,
            ),
        )

    def select(
        self,
        tracks: list[MusicMetadata],
    ) -> MusicSelection | None:

        candidates = []

        for track in tracks:

            # Exclude synthetic test tracks
            if track.path.stem.lower().startswith("test_"):
                continue

            try:
                analysis = self.detector.analyze(
                    track.path
                )

                if analysis.beat_count == 0:
                    continue

                score = (
                    self.tempo_score(analysis.bpm) * 0.70
                    + self.duration_score(
                        track.duration
                    ) * 0.30
                )

                candidates.append(
                    MusicSelection(
                        track=track,
                        analysis=analysis,
                        score=round(score, 2),
                    )
                )

                console.print(
                    f"{track.path.name}: "
                    f"{analysis.bpm:.2f} BPM "
                    f"- Score: {score:.2f}"
                )

            except Exception as error:
                console.print(
                    f"Skipping {track.path.name}: {error}",
                    markup=False,
                )

        if not candidates:
            return None

        return max(
            candidates,
            key=lambda candidate: candidate.score,
        )
