
# Changelog

All notable changes to AI Video Studio will be documented here.

## [0.3.0] - Unreleased

### Planned
- Multiple editing categories: Travel, Food, Lifestyle,
  Sport, Cinematic and Custom.
- Configurable editing profiles.
- CLI category and aspect ratio selection.
- Automatic music selection and beat detection.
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
- Intel Quick Sync hardware encoding.
- Automatic CPU fallback.
- Configurable quality thresholds.
- 32 passing unit tests.

### Performance
- CPU rendering: 53.40 seconds.
- Intel Quick Sync rendering: 30.38 seconds.
- Observed processing time reduction: 43.1%.
- Output duration: 30 seconds.

### Improved
- Temporary file management.
- FFmpeg error handling.
- Configurable video encoding.
- Removal of source metadata during clip encoding.

## [0.1.0]

### Added
- Automatic video discovery.
- FFprobe metadata extraction.
- Automatic clip selection.
- Vertical video cropping.
- 1080x1920 MP4 export at 30 FPS.
- YAML configuration.
- Basic unit tests.
- Local Windows execution.
