
from pathlib import Path

import numpy as np

from src.config import AnalysisConfig
from src.models import FrameAnalysis, ClipAnalysis


class QualityScorer:

    def __init__(self, config: AnalysisConfig):
        self.config = config

    
    def sharpness_score(self, value: float) -> float:

        reference = self.config.sharpness_reference

        return min(
            100.0,
            max(0.0, value / reference * 100),
        )

    def brightness_score(self, value: float) -> float:

        ideal = self.config.ideal_brightness

        if value <= ideal:
            score = value / ideal * 100
        else:
            score = (
                (255 - value) / (255 - ideal) * 100
            )

        return max(0.0, min(100.0, score))


    def contrast_score(self, value: float) -> float:

        return min(
            100.0,
            max(0.0, value / 60 * 100),
        )

    def score_clip(
        self,
        source: Path,
        start: float,
        end: float,
        frames: list[FrameAnalysis],
    ) -> ClipAnalysis:

        selected = [
            frame
            for frame in frames
            if start <= frame.timestamp < end
        ]

        if not selected:
            return ClipAnalysis(
                source=source,
                start=start,
                end=end,
                sharpness=0,
                brightness=0,
                contrast=0,
                blur_ratio=1.0,
                score=0,
            )

        sharpness = float(np.mean([
            frame.sharpness
            for frame in selected
        ]))

        brightness = float(np.mean([
            frame.brightness
            for frame in selected
        ]))

        contrast = float(np.mean([
            frame.contrast
            for frame in selected
        ]))

        blur_ratio = sum(
            frame.is_blurry
            for frame in selected
        ) / len(selected)

        weights = self.config.weights

        score = (
            self.sharpness_score(sharpness)
            * weights.sharpness
            + self.brightness_score(brightness)
            * weights.brightness
            + self.contrast_score(contrast)
            * weights.contrast
        )

        # Penalize blurry sequences
        score *= 1 - blur_ratio * 0.7

        return ClipAnalysis(
            source=source,
            start=start,
            end=end,
            sharpness=sharpness,
            brightness=brightness,
            contrast=contrast,
            blur_ratio=blur_ratio,
            score=round(score, 2),
        )
