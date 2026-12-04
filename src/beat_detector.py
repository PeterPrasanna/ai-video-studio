
from pathlib import Path

import librosa
import numpy as np

from src.models import BeatAnalysis


class BeatDetector:

    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate

    def analyze(self, path: Path) -> BeatAnalysis:

        if not path.is_file():
            raise FileNotFoundError(path)

        audio, sample_rate = librosa.load(
            str(path),
            sr=self.sample_rate,
            mono=True,
        )

        if audio.size == 0:
            raise ValueError("Empty audio file")

        duration = float(
            librosa.get_duration(
                y=audio,
                sr=sample_rate,
            )
        )

        tempo, beat_frames = librosa.beat.beat_track(
            y=audio,
            sr=sample_rate,
            trim=False,
        )

        bpm = float(
            np.asarray(tempo).reshape(-1)[0]
        )

        beat_times = librosa.frames_to_time(
            beat_frames,
            sr=sample_rate,
        )

        beats = tuple(
            float(timestamp)
            for timestamp in beat_times
            if 0 <= timestamp < duration
        )

        return BeatAnalysis(
            bpm=round(bpm, 2),
            beats=beats,
            duration=duration,
        )
