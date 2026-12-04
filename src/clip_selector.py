
from src.models import VideoMetadata, VideoClip


class ClipSelector:

    def __init__(
        self,
        target_duration: float = 30,
        min_duration: float = 2,
        max_duration: float = 4,
    ):
        if not 0 < min_duration <= max_duration:
            raise ValueError("Invalid clip duration settings")

        if target_duration <= 0:
            raise ValueError("Invalid target duration")

        self.target_duration = target_duration
        self.min_duration = min_duration
        self.max_duration = max_duration

    def select(
        self,
        videos: list[VideoMetadata],
    ) -> list[VideoClip]:

        if not videos:
            return []

        clips: list[VideoClip] = []

        remaining = self.target_duration

        positions = {
            video.path: 0.0
            for video in videos
        }

        # Round-robin selection for video diversity
        while remaining > 1e-6:

            progress = False

            for video in videos:

                if remaining <= 1e-6:
                    break

                start = positions[video.path]

                available = video.duration - start

                if available <= 1e-6:
                    continue

                duration = min(
                    self.max_duration,
                    available,
                    remaining,
                )

                # Avoid creating unnecessary short tails
                tail = available - duration

                if 0 < tail < self.min_duration:
                    if available <= remaining:
                        if available <= self.max_duration:
                            duration = available
                        elif available >= 2 * self.min_duration:
                            duration = available / 2

                if duration < self.min_duration:
                    continue

                end = start + duration

                clips.append(
                    VideoClip(
                        source=video.path,
                        start=start,
                        end=end,
                        score=0.0,
                    )
                )

                positions[video.path] = end

                remaining -= duration
                progress = True

            if not progress:
                break

        # Fill the remaining duration when necessary.
        # Short clips are allowed as a fallback.
        if remaining > 1e-6:

            for video in videos:

                while remaining > 1e-6:

                    start = positions[video.path]
                    available = video.duration - start

                    if available <= 1e-6:
                        break

                    duration = min(
                        available,
                        remaining,
                        self.max_duration,
                    )

                    end = start + duration

                    clips.append(
                        VideoClip(
                            source=video.path,
                            start=start,
                            end=end,
                            score=0.0,
                        )
                    )

                    positions[video.path] = end
                    remaining -= duration

                if remaining <= 1e-6:
                    break

        return clips
