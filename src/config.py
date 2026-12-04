
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, model_validator


ROOT_DIR = Path(__file__).resolve().parent.parent


class ProjectConfig(BaseModel):
    name: str
    version: str


class VideoConfig(BaseModel):
    style: str = "food"
    duration: int = Field(default=30, gt=0)
    width: int = Field(default=1080, gt=0, multiple_of=2)
    height: int = Field(default=1920, gt=0, multiple_of=2)
    fps: int = Field(default=30, gt=0)
    format: Literal["mp4"] = "mp4"


class ClipsConfig(BaseModel):
    min_duration: float = Field(default=2, gt=0)
    max_duration: float = Field(default=4, gt=0)

    @model_validator(mode="after")
    def validate_durations(self):
        if self.min_duration > self.max_duration:
            raise ValueError(
                "min_duration must not exceed max_duration"
            )
        return self


class EncodingConfig(BaseModel):
    codec: str = "libx264"
    preset: str = "fast"
    crf: int = Field(default=20, ge=0, le=51)
    threads: int = Field(default=4, gt=0)
    hardware_acceleration: bool = False
    hardware_codec: Literal["h264_qsv"] = "h264_qsv"
    hardware_quality: int = Field(default=23, ge=1, le=51)
    fallback_to_cpu: bool = True


class PathsConfig(BaseModel):
    input: Path
    output: Path
    temp: Path
    music: Path


class FeaturesConfig(BaseModel):
    smart_selection: bool = False
    blur_detection: bool = False
    beat_sync: bool = False
    color_correction: bool = False
    transitions: bool = False


class QualityWeights(BaseModel):
    sharpness: float = Field(default=0.50, ge=0, le=1)
    brightness: float = Field(default=0.30, ge=0, le=1)
    contrast: float = Field(default=0.20, ge=0, le=1)

    @model_validator(mode="after")
    def validate_weights(self):
        total = (
            self.sharpness
            + self.brightness
            + self.contrast
        )

        if abs(total - 1.0) > 1e-6:
            raise ValueError("Quality weights must sum to 1")

        return self


class AnalysisConfig(BaseModel):
    sample_fps: float = Field(default=2, gt=0)
    resize_width: int = Field(default=480, gt=0)
    blur_threshold: float = Field(default=80, gt=0)
    min_brightness: float = Field(default=40, ge=0, le=255)
    max_brightness: float = Field(default=220, ge=0, le=255)
    min_quality_score: float = Field(default=50, ge=0, le=100)
    weights: QualityWeights = Field(
        default_factory=QualityWeights
    )
    sharpness_reference: float = Field(
        default=5000.0, gt=0
    )
    ideal_brightness: float = Field(
        default=115, gt=0, lt=255
    )
    max_blur_ratio: float = Field(
        default=0.30, ge=0, le=1
    )

    @model_validator(mode="after")
    def validate_brightness(self):
        if self.min_brightness >= self.max_brightness:
            raise ValueError("Invalid brightness range")

        return self


class Settings(BaseModel):
    project: ProjectConfig
    video: VideoConfig
    clips: ClipsConfig
    encoding: EncodingConfig
    paths: PathsConfig
    features: FeaturesConfig
    analysis: AnalysisConfig = Field(
        default_factory=AnalysisConfig
    )


def load_settings(
    config_path: Path | None = None,
) -> Settings:

    config_path = config_path or (
        ROOT_DIR / "config" / "settings.yaml"
    )

    with config_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    settings = Settings.model_validate(data)

    for name in PathsConfig.model_fields:
        path = ROOT_DIR / getattr(settings.paths, name)
        path.mkdir(parents=True, exist_ok=True)
        setattr(settings.paths, name, path)

    return settings
