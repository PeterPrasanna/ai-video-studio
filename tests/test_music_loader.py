
from src.music_loader import MusicLoader


def test_discover_music(tmp_path):

    (tmp_path / "song.mp3").touch()
    (tmp_path / "song.wav").touch()
    (tmp_path / "notes.txt").touch()

    loader = MusicLoader(tmp_path)

    assert len(loader.discover_music()) == 2


def test_empty_music_directory(tmp_path):

    loader = MusicLoader(tmp_path)

    assert loader.discover_music() == []


def test_missing_music_directory(tmp_path):

    loader = MusicLoader(tmp_path / "missing")

    assert loader.discover_music() == []


def test_category_filter(tmp_path):

    travel = tmp_path / "travel"
    food = tmp_path / "food"

    travel.mkdir()
    food.mkdir()

    (travel / "summer.mp3").touch()
    (food / "restaurant.wav").touch()

    loader = MusicLoader(tmp_path)

    tracks = loader.discover_music("travel")

    assert len(tracks) == 1
    assert tracks[0].name == "summer.mp3"


def test_uppercase_extension(tmp_path):

    (tmp_path / "music.MP3").touch()

    loader = MusicLoader(tmp_path)

    assert len(loader.discover_music()) == 1


def test_recursive_discovery(tmp_path):

    directory = tmp_path / "travel"
    directory.mkdir()

    (directory / "summer.wav").touch()

    loader = MusicLoader(tmp_path)

    assert len(loader.discover_music()) == 1
