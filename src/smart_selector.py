
from collections import defaultdict
from pathlib import Path

from src.config import Settings
from src.models import ClipAnalysis, VideoClip


class SmartSelector:

    def __init__(self, settings: Settings):
        self.settings = settings

    def is_accepted(
        self,
        clip: ClipAnalysis,
    ) -> bool:

        config = self.settings.analysis

        return (
            clip.score >= config.min_quality_score
            and clip.blur_ratio <= config.max_blur_ratio
        )

    def select(
        self,
        candidates: list[ClipAnalysis],
    ) -> list[VideoClip]:

        accepted = [
            clip
            for clip in candidates
            if self.is_accepted(clip)
            and clip.duration > 0
        ]

        if not accepted:
            return []

        accepted.sort(
            key=lambda clip: clip.score,
            reverse=True,
        )

        selected: list[VideoClip] = []

        source_usage: dict[Path, float] = defaultdict(float)

        remaining = float(
            self.settings.video.duration
        )

        max_duration = (
            self.settings.clips.max_duration
        )

        while accepted and remaining > 1e-6:

            # Quality score with a diversity penalty
            accepted.sort(
                key=lambda clip: (
                    clip.score
                    - source_usage[clip.source] * 2
                ),
                reverse=True,
            )

            candidate = accepted.pop(0)

            duration = min(
                candidate.duration,
                remaining,
                max_duration,
            )

            start = candidate.start
            end = start + duration

            overlaps = any(
                clip.source == candidate.source
                and start < clip.end
                and end > clip.start
                for clip in selected
            )

            if overlaps:
                continue

            selected.append(
                VideoClip(
                    source=candidate.source,
                    start=start,
                    end=end,
                    score=candidate.score,
                )
            )

            source_usage[candidate.source] += duration

            remaining -= duration

        return selected
