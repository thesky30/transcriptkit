from pathlib import Path

import pytest

from transcriptkit.core.errors import MediaProcessingError
from transcriptkit.core.models import Transcript
from transcriptkit.core.pipeline import run_media_file_pipeline


class FakeTranscriber:
    def __init__(self) -> None:
        self.audio_paths: list[Path] = []

    def transcribe(self, audio_path: Path) -> Transcript:
        self.audio_paths.append(audio_path)
        return Transcript(text="First idea. More detail.", language="en")


class FakeUrlTranscriber:
    def __init__(self):
        self.urls: list[str] = []

    def transcribe_url(self, audio_url: str) -> Transcript:
        self.urls.append(audio_url)
        return Transcript(text="云端转写。", language="zh")


class FakeUploadedAudio:
    def __init__(self):
        self.url = "https://signed.example.com/audio.mp3"
        self.cleaned = False

    def cleanup(self) -> None:
        self.cleaned = True


class FakeUploader:
    def __init__(self):
        self.uploaded_paths: list[Path] = []
        self.uploaded = FakeUploadedAudio()

    def upload_for_asr(self, audio_path: Path) -> FakeUploadedAudio:
        self.uploaded_paths.append(audio_path)
        return self.uploaded


class FakeStructurer:
    def structure(self, **kwargs):
        from transcriptkit.structuring.non_earnings import build_non_earnings_document

        return build_non_earnings_document(**kwargs)


def test_run_media_file_pipeline_writes_markdown(tmp_path, monkeypatch):
    media = tmp_path / "My Video.mp4"
    media.write_bytes(b"video")
    output_dir = tmp_path / "out"
    fake_transcriber = FakeTranscriber()

    monkeypatch.setattr("transcriptkit.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        assert input_path == media.resolve()
        assert work_dir == output_dir.resolve() / "_work"
        audio = work_dir / "my-video.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("transcriptkit.core.pipeline.normalize_audio", fake_normalize_audio)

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

    monkeypatch.setattr("transcriptkit.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "my-video.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("transcriptkit.core.pipeline.normalize_audio", fake_normalize_audio)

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


def test_run_media_file_pipeline_can_use_cloud_asr_with_uploaded_audio(tmp_path, monkeypatch):
    media = tmp_path / "My Video.mp4"
    media.write_bytes(b"video")
    output_dir = tmp_path / "out"
    uploader = FakeUploader()
    url_transcriber = FakeUrlTranscriber()

    monkeypatch.setattr("transcriptkit.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "my-video.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("transcriptkit.core.pipeline.normalize_audio", fake_normalize_audio)

    output = run_media_file_pipeline(
        media,
        output_dir,
        use_cloud_asr=True,
        storage_uploader=uploader,
        url_transcriber=url_transcriber,
        structurer=FakeStructurer(),
    )

    assert uploader.uploaded_paths == [output_dir.resolve() / "_work" / "my-video.normalized.mp3"]
    assert url_transcriber.urls == ["https://signed.example.com/audio.mp3"]
    assert uploader.uploaded.cleaned is True
    assert output.primary_file.name == "my-video.zh.md"
    assert "云端转写。" in output.primary_file.read_text(encoding="utf-8")
