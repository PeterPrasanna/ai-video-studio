
from pathlib import Path

import pytest

from src.models import VideoMetadata
from src.clip_selector import ClipSelector


def make_video(
    name: str,
    duration: float,
) -> VideoMetadata:

    return VideoMetadata(
        path=Path(name),
        duration=duration,
        width=3840,
        height=2160,
        fps=29.97,
        codec="hevc",
        has_audio=True,
    )


def test_target_duration():

    videos = [
        make_video("video1.mp4", 15),
        make_video("video2.mp4", 15),
        make_video("video3.mp4", 15),
    ]

    clips = ClipSelector().select(videos)

    assert sum(
        clip.duration for clip in clips
    ) == pytest.approx(30)


def test_empty_input():

    assert ClipSelector().select([]) == []


def test_insufficient_duration():

    videos = [
        make_video("video1.mp4", 5),
        make_video("video2.mp4", 5),
    ]

    clips = ClipSelector().select(videos)

    assert sum(
        clip.duration for clip in clips
    ) == pytest.approx(10)


def test_clip_boundaries():

    videos = [
        make_video("video1.mp4", 7.5),
        make_video("video2.mp4", 8.5),
    ]

    clips = ClipSelector().select(videos)

    durations = {
        video.path: video.duration
        for video in videos
    }

    for clip in clips:

        assert clip.start >= 0
        assert clip.end <= durations[clip.source] + 1e-6
        assert clip.duration <= 4.000001


def test_no_overlapping_clips():

    videos = [
        make_video("video1.mp4", 20),
        make_video("video2.mp4", 20),
    ]

    clips = ClipSelector().select(videos)

    for video in videos:

        selected = sorted(
            [
                clip for clip in clips
                if clip.source == video.path
            ],
            key=lambda clip: clip.start,
        )

        for previous, current in zip(
            selected, selected[1:]
        ):
            assert previous.end <= current.start + 1e-6


def test_real_dji_durations():

    durations = [
        2.44, 10.11, 7.71,
        8.07, 7.91, 4.77,
    ]

    videos = [
        make_video(f"dji_{i}.mp4", duration)
        for i, duration in enumerate(durations)
    ]

    clips = ClipSelector().select(videos)

    assert sum(
        clip.duration for clip in clips
    ) == pytest.approx(30)

    assert len({
        clip.source for clip in clips
    }) == 6
