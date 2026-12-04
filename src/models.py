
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
