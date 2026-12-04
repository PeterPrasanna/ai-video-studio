
from pathlib import Path

import pytest
import librosa
import soundfile as sf

from src.beat_detector import BeatDetector
from src.models import BeatAnalysis


def test_missing_audio_file():

    detector = BeatDetector()

    with pytest.raises(FileNotFoundError):
        detector.analyze(Path("missing.wav"))


def test_beat_interval():

    analysis = BeatAnalysis(
        bpm=120,
        beats=(0.5, 1.0, 1.5),
        duration=2.0,
    )

    assert analysis.beat_interval == 0.5


def test_beat_count():

    analysis = BeatAnalysis(
        bpm=120,
        beats=(0.5, 1.0, 1.5),
        duration=2.0,
    )

    assert analysis.beat_count == 3


def test_zero_bpm():

    analysis = BeatAnalysis(
        bpm=0,
        beats=(),
        duration=10.0,
    )

    assert analysis.beat_interval == 0


def test_detect_120_bpm(tmp_path):

    sample_rate = 22050

    audio = librosa.clicks(
        times=[i * 0.5 for i in range(40)],
        sr=sample_rate,
        length=20 * sample_rate,
    )

    path = tmp_path / "test_120bpm.wav"

    sf.write(path, audio, sample_rate)

    detector = BeatDetector()
    analysis = detector.analyze(path)

    assert analysis.bpm == pytest.approx(
        120,
        abs=5,
    )

    assert analysis.beat_count > 20

    assert analysis.duration == pytest.approx(
        20,
        abs=0.1,
    )
