
import pytest
from pydantic import ValidationError

from src.profile_manager import (
    ProfileManager,
    MusicProfile,
    ColorProfile,
    TransitionProfile,
)


def test_available_profiles():
    manager = ProfileManager()

    assert set(manager.available_profiles()) == {
        "travel",
        "food",
        "lifestyle",
        "sport",
        "cinematic",
        "custom",
    }


@pytest.mark.parametrize(
    "category",
    [
        "travel",
        "food",
        "lifestyle",
        "sport",
        "cinematic",
        "custom",
    ],
)
def test_load_profile(category):
    profile = ProfileManager().load(category)

    assert profile.name
    assert profile.clips.min_duration > 0
    assert (
        profile.clips.max_duration
        >= profile.clips.min_duration
    )


def test_travel_profile():
    profile = ProfileManager().load("travel")

    assert profile.name == "Travel"
    assert profile.clips.min_duration == 2.0
    assert profile.clips.max_duration == 5.0


def test_food_profile():
    profile = ProfileManager().load("food")

    assert profile.name == "Food"
    assert profile.clips.max_duration == 3.0


def test_unknown_category():
    with pytest.raises(ValueError):
        ProfileManager().load("unknown")


def test_category_normalization():
    profile = ProfileManager().load(" TRAVEL ")

    assert profile.name == "Travel"


def test_invalid_bpm():
    with pytest.raises(ValidationError):
        MusicProfile(min_bpm=150, max_bpm=90)


def test_invalid_saturation():
    with pytest.raises(ValidationError):
        ColorProfile(saturation=-1)


def test_invalid_transition_duration():
    with pytest.raises(ValidationError):
        TransitionProfile(duration=-0.5)
