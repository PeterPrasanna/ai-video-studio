
from pathlib import Path

from src.config import load_settings
from src.editor import VideoEditor
from src.models import VideoClip


def make_editor(hardware=False):
    settings = load_settings()
    settings.encoding.hardware_acceleration = hardware

    return VideoEditor(settings)


def test_cpu_encoder():
    editor = make_editor(False)

    assert editor.encoder == "libx264"


def test_gpu_encoder():
    editor = make_editor(True)

    assert editor.encoder == "h264_qsv"


def test_cpu_pixel_format():
    editor = make_editor(False)

    assert "format=yuv420p" in editor.build_video_filter()


def test_gpu_pixel_format():
    editor = make_editor(True)

    assert "format=nv12" in editor.build_video_filter()


def test_cpu_encoding_args():
    editor = make_editor(False)

    args = editor.build_encoding_args()

    assert "libx264" in args
    assert "-crf" in args
    assert "-threads" in args


def test_gpu_encoding_args():
    editor = make_editor(True)

    args = editor.build_encoding_args()

    assert "h264_qsv" in args
    assert "-global_quality" in args
    assert "-crf" not in args


def test_build_command():
    editor = make_editor(False)

    clip = VideoClip(
        source=Path("input/video.mp4"),
        start=2,
        end=6,
    )

    command = editor.build_command(
        clip,
        Path("temp/clip.mp4"),
    )

    assert command[0] == "ffmpeg"
    assert "-ss" in command
    assert "-t" in command
    assert "-vf" in command
    assert "-an" in command
    assert "-map_metadata" in command


def test_gpu_fallback(monkeypatch, tmp_path):
    editor = make_editor(True)

    editor.settings.paths.temp = tmp_path
    editor.settings.encoding.fallback_to_cpu = True

    calls = []

    def fake_process(clips):
        calls.append(editor.encoder)

        if editor.use_hardware:
            raise RuntimeError("Simulated GPU failure")

        return [tmp_path / "clip_001.mp4"]

    monkeypatch.setattr(
        editor,
        "process_clips",
        fake_process,
    )

    clips = [
        VideoClip(
            source=Path("video.mp4"),
            start=0,
            end=4,
        )
    ]

    result = editor.process(clips)

    assert calls == ["h264_qsv", "libx264"]
    assert editor.encoder == "libx264"
    assert len(result) == 1
