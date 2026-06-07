import subprocess
from pathlib import Path

import pytest

from transcriptkit.core.errors import MediaProcessingError
from transcriptkit.media.ffmpeg import probe_duration, run_ffmpeg_normalize
from transcriptkit.media.normalizer import normalize_audio


def test_probe_duration_parses_ffprobe_json(tmp_path, monkeypatch):
    media = tmp_path / "sample.mp4"
    media.write_bytes(b"media")

    def fake_run(command, capture_output, text, check):
        assert command[0] == "ffprobe"
        return subprocess.CompletedProcess(command, 0, stdout='{"format":{"duration":"12.5"}}')

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert probe_duration(media) == 12.5


def test_probe_duration_rejects_missing_file():
    with pytest.raises(MediaProcessingError, match="Media file does not exist"):
        probe_duration(Path("missing.mp4"))


def test_run_ffmpeg_normalize_wraps_subprocess_failure(tmp_path, monkeypatch):
    def fake_run(command, capture_output, text, check):
        raise subprocess.CalledProcessError(1, command, stderr="bad media")

    monkeypatch.setattr(subprocess, "run", fake_run)

    with pytest.raises(MediaProcessingError, match="Unable to normalize media audio"):
        run_ffmpeg_normalize(tmp_path / "in.mp4", tmp_path / "out.mp3")


def test_normalize_audio_writes_expected_output_path(tmp_path, monkeypatch):
    media = tmp_path / "My Video.mp4"
    media.write_bytes(b"media")

    def fake_run_ffmpeg(input_path, output_path):
        assert input_path == media
        output_path.write_bytes(b"mp3")

    monkeypatch.setattr("transcriptkit.media.normalizer.run_ffmpeg_normalize", fake_run_ffmpeg)

    output = normalize_audio(media, tmp_path / "work")

    assert output.name == "my-video.normalized.mp3"
    assert output.read_bytes() == b"mp3"

