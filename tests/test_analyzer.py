
import cv2
import numpy as np
import pytest

from src.analyzer import VideoAnalyzer
from src.config import AnalysisConfig


@pytest.fixture
def analyzer():
    return VideoAnalyzer(AnalysisConfig())


def test_dark_frame(analyzer):

    frame = np.zeros(
        (480, 480, 3),
        dtype=np.uint8,
    )

    result = analyzer.analyze_frame(frame)

    assert result.brightness == 0
    assert result.is_blurry is True


def test_bright_frame(analyzer):

    frame = np.full(
        (480, 480, 3),
        255,
        dtype=np.uint8,
    )

    result = analyzer.analyze_frame(frame)

    assert result.brightness == 255


def test_sharp_frame(analyzer):

    frame = np.zeros(
        (480, 480, 3),
        dtype=np.uint8,
    )

    for x in range(0, 480, 10):
        frame[:, x:x + 5] = 255

    result = analyzer.analyze_frame(frame)

    assert result.sharpness > 80
    assert result.is_blurry is False


def test_blur_detection(analyzer):

    frame = np.zeros(
        (480, 480, 3),
        dtype=np.uint8,
    )

    for x in range(0, 480, 10):
        frame[:, x:x + 5] = 255

    blurred = cv2.GaussianBlur(
        frame,
        (31, 31),
        0,
    )

    sharp_result = analyzer.analyze_frame(frame)
    blur_result = analyzer.analyze_frame(blurred)

    assert blur_result.sharpness < sharp_result.sharpness
    assert blur_result.is_blurry is True


def test_resize_frame(analyzer):

    frame = np.zeros(
        (2160, 3840, 3),
        dtype=np.uint8,
    )

    resized = analyzer.resize_frame(frame)

    assert resized.shape[1] == 480
    assert resized.shape[0] == 270


def test_invalid_frame(analyzer):

    with pytest.raises(ValueError):
        analyzer.analyze_frame(None)
