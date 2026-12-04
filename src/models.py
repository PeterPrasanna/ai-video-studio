
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class VideoMetadata:
    path: Path
    duration: float
    width: int
    height: int
    fps: float
    codec: str
    has_audio: bool

    @property
    def is_vertical(self) -> bool:
        return self.height > self.width

    @property
    def resolution(self) -> str:
        return f"{self.width}x{self.height}"


@dataclass(frozen=True)
class VideoClip:
    source: Path
    start: float
    end: float
    score: float = 0.0

    def __post_init__(self):
        if self.start < 0 or self.end <= self.start:
            raise ValueError("Invalid clip boundaries")

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass(frozen=True)
class FrameAnalysis:
    timestamp: float
    sharpness: float
    brightness: float
    contrast: float
    is_blurry: bool


@dataclass(frozen=True)
class ClipAnalysis:
    source: Path
    start: float
    end: float
    sharpness: float
    brightness: float
    contrast: float
    blur_ratio: float
    score: float

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass(frozen=True)
class MusicMetadata:
    path: Path
    duration: float
    sample_rate: int
    channels: int


@dataclass(frozen=True)
class BeatAnalysis:
    bpm: float
    beats: tuple[float, ...]
    duration: float

    @property
    def beat_count(self) -> int:
        return len(self.beats)

    @property
    def beat_interval(self) -> float:
        return 60.0 / self.bpm if self.bpm > 0 else 0.0

@dataclass(frozen=True)
class MusicSelection:
    track: MusicMetadata
    analysis: BeatAnalysis
    score: float