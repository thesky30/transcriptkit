from pathlib import Path

import pytest

from video2text.core.errors import MediaProcessingError
from video2text.core.models import Transcript
from video2text.core.pipeline import run_media_file_pipeline


class FakeTranscriber:
    def __init__(self) -> None:
        self.audio_paths: list[Path] = []

    def transcribe(self, audio_path: Path) -> Transcript:
        self.audio_paths.append(audio_path)
        return Transcript(text="First idea. More detail.", language="en")


def test_run_media_file_pipeline_writes_markdown(tmp_path, monkeypatch):
    media = tmp_path / "My Video.mp4"
    media.write_bytes(b"video")
    output_dir = tmp_path / "out"
    fake_transcriber = FakeTranscriber()

    monkeypatch.setattr("video2text.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        assert input_path == media.resolve()
        assert work_dir == output_dir.resolve() / "_work"
        audio = work_dir / "my-video.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("video2text.core.pipeline.normalize_audio", fake_normalize_audio)

    output = run_media_file_pipeline(media, output_dir, transcriber=fake_transcriber)

    assert output.primary_file == output_dir.resolve() / "my-video.en.md"
    assert output.primary_file.exists()
    assert "# My Video" in output.primary_file.read_text(encoding="utf-8")
    assert fake_transcriber.audio_paths == [output_dir.resolve() / "_work" / "my-video.normalized.mp3"]


def test_run_media_file_pipeline_can_write_both_original_and_chinese_outputs(tmp_path, monkeypatch):
    media = tmp_path / "My Video.mp4"
    media.write_bytes(b"video")
    output_dir = tmp_path / "out"

    class FakeTranslator:
        def translate_markdown(self, markdown: str) -> str:
            return "# 我的视频\n\n中文版本。\n"

    monkeypatch.setattr("video2text.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "my-video.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("video2text.core.pipeline.normalize_audio", fake_normalize_audio)

    output = run_media_file_pipeline(
        media,
        output_dir,
        transcriber=FakeTranscriber(),
        language_option="both",
        translator=FakeTranslator(),
    )

    assert output.primary_file.name == "my-video.en.md"
    assert output.secondary_files == [output_dir.resolve() / "my-video.zh.md"]
    assert output.secondary_files[0].read_text(encoding="utf-8").startswith("# 我的视频")


def test_run_media_file_pipeline_rejects_missing_file(tmp_path):
    with pytest.raises(MediaProcessingError, match="Media file does not exist"):
        run_media_file_pipeline(tmp_path / "missing.mp4", tmp_path / "out", transcriber=FakeTranscriber())
