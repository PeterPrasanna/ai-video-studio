
# Changelog

All notable changes to AI Video Studio will be documented here.

## [0.3.0] - Unreleased

### Planned
- Multiple editing categories:
  - Travel (default)
  - Food
  - Lifestyle
  - Sport
  - Cinematic
  - Custom
- Configurable editing profiles.
- CLI category, duration and aspect ratio selection.
- Automatic music integration.
- BPM and beat detection.
- Beat-synchronized video editing.
- Category-specific color grading.
- Automatic video transitions.

## [0.2.0] - 2026-12-04

### Added
- OpenCV-based video analysis.
- Automatic blur detection.
- Sharpness, brightness and contrast scoring.
- Smart clip selection.
- Source diversity and overlap prevention.
- Configurable quality thresholds.
- Intel Quick Sync hardware encoding (H.264 QSV).
- Automatic CPU fallback.
- 32 passing unit tests.

### Improved
- FFmpeg error handling.
- Temporary file management.
- Configurable encoding parameters.
- Source metadata removal during clip encoding.

### Performance

Local benchmark on Intel Core i7-1185G7,
Intel Iris Xe and 16 GB RAM.

| Metric | CPU | Intel Quick Sync |
|---|---:|---:|
| Processing time | 53.40s | 30.38s |
| Output duration | 30s | 30s |

- Observed processing time reduction: 43.1%.
- Observed speedup: 1.76x.

Results may vary depending on source footage,
encoding settings and hardware.

## [0.1.0]

### Added
- Automatic video discovery.
- FFprobe metadata extraction.
- Automatic clip selection.
- Vertical video cropping.
- MP4 export at 1080x1920 and 30 FPS.
- YAML-based configuration.
- FFmpeg CPU encoding.
- Initial unit tests.
- Local Windows execution.
