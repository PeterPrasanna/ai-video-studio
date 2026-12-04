
from pathlib import Path

from src.config import AnalysisConfig
from src.models import FrameAnalysis
from src.quality_scorer import QualityScorer


def make_frame(
    sharpness=5000,
    brightness=115,
    contrast=60,
    is_blurry=False,
):
    return FrameAnalysis(
        timestamp=0.5,
        sharpness=sharpness,
        brightness=brightness,
        contrast=contrast,
        is_blurry=is_blurry,
    )


def test_high_quality():

    scorer = QualityScorer(AnalysisConfig())

    result = scorer.score_clip(
        Path("test.mp4"),
        0,
        3,
        [make_frame()],
    )

    assert result.score >= 90


def test_blurry_clip():

    scorer = QualityScorer(AnalysisConfig())

    result = scorer.score_clip(
        Path("test.mp4"),
        0,
        3,
        [
            make_frame(
                sharpness=10,
                is_blurry=True,
            )
        ],
    )

    assert result.score < 50
    assert result.blur_ratio == 1.0


def test_dark_clip():

    scorer = QualityScorer(AnalysisConfig())

    assert scorer.brightness_score(10) < 50


def test_empty_frames():

    scorer = QualityScorer(AnalysisConfig())

    result = scorer.score_clip(
        Path("test.mp4"),
        0,
        3,
        [],
    )

    assert result.score == 0


def test_score_boundaries():

    scorer = QualityScorer(AnalysisConfig())

    result = scorer.score_clip(
        Path("test.mp4"),
        0,
        3,
        [make_frame(sharpness=10000)],
    )

    assert 0 <= result.score <= 100
