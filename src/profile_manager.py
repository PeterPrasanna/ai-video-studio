
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, model_validator

from src.config import ClipsConfig


ROOT_DIR = Path(__file__).resolve().parents[1]
PROFILES_DIR = ROOT_DIR / "config" / "profiles"


class ColorProfile(BaseModel):
    brightness: float = Field(default=0.0, ge=-1, le=1)
    contrast: float = Field(default=1.0, gt=0, le=2)
    saturation: float = Field(default=1.0, ge=0, le=3)
    gamma: float = Field(default=1.0, gt=0, le=3)


class TransitionProfile(BaseModel):
    type: Literal["fade", "dissolve", "wipeleft"] = "fade"
    duration: float = Field(default=0.3, gt=0, le=2)


class MusicProfile(BaseModel):
    min_bpm: int = Field(default=60, gt=0)
    max_bpm: int = Field(default=180, gt=0)
    volume: float = Field(default=0.8, ge=0, le=1)

    @model_validator(mode="after")
    def validate_bpm(self):
        if self.min_bpm > self.max_bpm:
            raise ValueError(
                "min_bpm must not exceed max_bpm"
            )
        return self


class EditingProfile(BaseModel):
    name: str
    description: str
    clips: ClipsConfig

    color: ColorProfile = Field(
        default_factory=ColorProfile
    )

    transitions: TransitionProfile = Field(
        default_factory=TransitionProfile
    )

    music: MusicProfile = Field(
        default_factory=MusicProfile
    )


class ProfileManager:

    def __init__(
        self,
        profiles_dir: Path = PROFILES_DIR,
    ):
        self.profiles_dir = profiles_dir

    def available_profiles(self) -> list[str]:
        return sorted(
            path.stem
            for path in self.profiles_dir.glob("*.yaml")
            if path.is_file()
        )

    def load(self, category: str) -> EditingProfile:

        category = category.strip().lower()

        if category not in self.available_profiles():
            available = ", ".join(
                self.available_profiles()
            )

            raise ValueError(
                f"Unknown category: {category}. "
                f"Available profiles: {available}"
            )

        path = self.profiles_dir / f"{category}.yaml"

        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

        return EditingProfile.model_validate(data)
