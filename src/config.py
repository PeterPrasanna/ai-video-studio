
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


class Settings(BaseModel):
    project: ProjectConfig
    video: VideoConfig
    clips: ClipsConfig
    encoding: EncodingConfig
    paths: PathsConfig
    features: FeaturesConfig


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
