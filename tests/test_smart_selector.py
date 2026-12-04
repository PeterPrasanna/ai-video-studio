
from pathlib import Path

import pytest

from src.config import load_settings
from src.models import ClipAnalysis
from src.smart_selector import SmartSelector


def make_clip(
    name,
    start=0,
    end=4,
    score=90,
    blur_ratio=0,
):
    return ClipAnalysis(
        source=Path(name),
        start=start,
        end=end,
        sharpness=4000,
        brightness=115,
        contrast=60,
        blur_ratio=blur_ratio,
        score=score,
    )


@pytest.fixture
def selector():
    return SmartSelector(load_settings())


def test_reject_blurry_clip(selector):

    candidates = [
        make_clip("blur.mp4", blur_ratio=0.8),
        make_clip("sharp.mp4"),
    ]

    clips = selector.select(candidates)

    assert len(clips) == 1
    assert clips[0].source.name == "sharp.mp4"


def test_reject_low_score(selector):

    candidates = [
        make_clip("bad.mp4", score=10)
    ]

    assert selector.select(candidates) == []


def test_target_duration(selector):

    candidates = [
        make_clip(f"video_{i}.mp4")
        for i in range(10)
    ]

    clips = selector.select(candidates)

    assert sum(
        clip.duration for clip in clips
    ) == pytest.approx(30)


def test_empty_candidates(selector):

    assert selector.select([]) == []


def test_no_overlapping_clips(selector):

    candidates = [
        make_clip("video.mp4", 0, 4),
        make_clip("video.mp4", 2, 6),
    ]

    clips = selector.select(candidates)

    assert len(clips) == 1


def test_insufficient_quality_footage(selector):

    candidates = [
        make_clip("good.mp4"),
        make_clip("bad.mp4", score=10),
    ]

    clips = selector.select(candidates)

    assert sum(
        clip.duration for clip in clips
    ) == pytest.approx(4)


def test_source_diversity(selector):

    candidates = [
        make_clip("a.mp4", 0, 4, score=95),
        make_clip("a.mp4", 4, 8, score=94),
        make_clip("b.mp4", 0, 4, score=90),
    ]

    clips = selector.select(candidates)

    assert clips[0].source.name == "a.mp4"
    assert clips[1].source.name == "b.mp4"
