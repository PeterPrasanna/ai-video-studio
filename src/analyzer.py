
import cv2
import numpy as np
from pathlib import Path
import math

from src.config import AnalysisConfig
from src.models import FrameAnalysis


class VideoAnalyzer:

    def __init__(self, config: AnalysisConfig):
        self.config = config

    def resize_frame(
        self,
        frame: np.ndarray,
    ) -> np.ndarray:

        height, width = frame.shape[:2]

        target_width = self.config.resize_width

        if width <= target_width:
            return frame

        ratio = target_width / width

        target_height = max(
            1, int(height * ratio)
        )

        return cv2.resize(
            frame,
            (target_width, target_height),
            interpolation=cv2.INTER_AREA,
        )

    def analyze_frame(
        self,
        frame: np.ndarray,
        timestamp: float = 0.0,
    ) -> FrameAnalysis:

        if frame is None or frame.size == 0:
            raise ValueError("Invalid frame")

        frame = self.resize_frame(frame)

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY,
        )

        sharpness = float(
            cv2.Laplacian(
                gray,
                cv2.CV_64F,
            ).var()
        )

        brightness = float(np.mean(gray))

        contrast = float(np.std(gray))

        is_blurry = (
            sharpness < self.config.blur_threshold
        )

        return FrameAnalysis(
            timestamp=timestamp,
            sharpness=sharpness,
            brightness=brightness,
            contrast=contrast,
            is_blurry=is_blurry,
        )

    
    def analyze_video(
        self,
        path: Path,
    ) -> list[FrameAnalysis]:

        capture = cv2.VideoCapture(str(path))

        if not capture.isOpened():
            capture.release()
            raise RuntimeError(
                f"Cannot open video: {path.name}"
            )

        results = []

        try:
            fps = capture.get(cv2.CAP_PROP_FPS)

            if not math.isfinite(fps) or fps <= 0:
                raise ValueError("Invalid video FPS")

            frame_interval = max(
                1,
                round(fps / self.config.sample_fps),
            )

            frame_index = 0

            while capture.grab():

                if frame_index % frame_interval == 0:

                    success, frame = capture.retrieve()

                    if success:
                        timestamp = frame_index / fps

                        analysis = self.analyze_frame(
                            frame,
                            timestamp,
                        )

                        results.append(analysis)

                frame_index += 1

        finally:
            capture.release()

        return results

