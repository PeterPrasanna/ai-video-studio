
from pathlib import Path
from unittest.mock import Mock

from src.models import MusicMetadata, BeatAnalysis
from src.music_selector import MusicSelector
from src.profile_manager import MusicProfile


def make_selector():

    detector = Mock()

    detector.analyze.return_value = BeatAnalysis(
        bpm=100,
        beats=(0.6, 1.2, 1.8),
        duration=60,
    )

    return MusicSelector(
        detector=detector,
        profile=MusicProfile(
            min_bpm=90,
            max_bpm=130,
        ),
        target_duration=30,
    )


def test_matching_tempo():
    assert make_selector().tempo_score(100) == 100


def test_outside_tempo():
    assert make_selector().tempo_score(150) < 100


def test_zero_tempo():
    assert make_selector().tempo_score(0) == 0


def test_duration_score():
    assert make_selector().duration_score(15) == 50


def test_empty_tracks():
    assert make_selector().select([]) is None


def test_select_music():

    track = MusicMetadata(
        path=Path("travel.mp3"),
        duration=60,
        sample_rate=44100,
        channels=2,
    )

    selection = make_selector().select([track])

    assert selection is not None
    assert selection.track == track
    assert selection.score == 100


def test_ignore_test_music():

    track = MusicMetadata(
        path=Path("test_120bpm.wav"),
        duration=60,
        sample_rate=44100,
        channels=1,
    )

    assert make_selector().select([track]) is None
