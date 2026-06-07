from pathlib import Path

from video2text.core.models import Transcript
from video2text.core.pipeline import run_media_url_pipeline
from video2text.sources.url_downloader import DownloadedMedia


class FakeDownloader:
    def __init__(self, media_path: Path, *, title: str | None = None) -> None:
        self.media_path = media_path
        self.title = title
        self.calls: list[tuple[str, Path]] = []

    def download(self, url: str, download_dir: Path):
        self.calls.append((url, download_dir))
        self.media_path.parent.mkdir(parents=True, exist_ok=True)
        self.media_path.write_bytes(b"video")
        if self.title:
            return DownloadedMedia(
                path=self.media_path,
                title=self.title,
                platform="Youtube",
                source_url=url,
            )
        return self.media_path


class FakeTranscriber:
    def transcribe(self, audio_path: Path) -> Transcript:
        return Transcript(text="Downloaded transcript.", language="en")


def test_run_media_url_pipeline_downloads_then_runs_media_file_pipeline(tmp_path, monkeypatch):
    downloaded_media = tmp_path / "downloads" / "sample.mp4"
    downloader = FakeDownloader(downloaded_media)
    output_dir = tmp_path / "out"

    def fake_media_file_pipeline(
        input_path,
        output_dir_arg,
        transcriber=None,
        source_title=None,
        source_platform="local_file",
        source_type="local_media",
        source_url=None,
        language_option="original",
        translator=None,
    ):
        assert input_path == downloaded_media
        assert output_dir_arg == output_dir
        assert isinstance(transcriber, FakeTranscriber)
        assert source_title is None
        assert source_platform == "media_url"
        assert source_type == "media_url"
        assert source_url == "https://example.com/watch"
        assert language_option == "original"
        assert translator is None
        from video2text.core.models import RenderedOutput

        output = output_dir / "sample.en.md"
        output_dir.mkdir(parents=True, exist_ok=True)
        output.write_text("# sample\n", encoding="utf-8")
        return RenderedOutput(primary_file=output)

    monkeypatch.setattr("video2text.core.pipeline.run_media_file_pipeline", fake_media_file_pipeline)

    output = run_media_url_pipeline(
        "https://example.com/watch",
        output_dir,
        downloader=downloader,
        transcriber=FakeTranscriber(),
    )

    assert output.primary_file == output_dir / "sample.en.md"
    assert downloader.calls == [("https://example.com/watch", output_dir.resolve() / "_downloads")]


def test_run_media_url_pipeline_uses_download_metadata_in_markdown(tmp_path, monkeypatch):
    downloaded_media = tmp_path / "downloaded.mp4"
    output_dir = tmp_path / "out"
    downloader = FakeDownloader(downloaded_media, title="Video Title")

    monkeypatch.setattr("video2text.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "downloaded.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("video2text.core.pipeline.normalize_audio", fake_normalize_audio)

    output = run_media_url_pipeline(
        "https://example.com/watch",
        output_dir,
        downloader=downloader,
        transcriber=FakeTranscriber(),
    )

    rendered = output.primary_file.read_text(encoding="utf-8")
    assert output.primary_file.name == "video-title.en.md"
    assert rendered.startswith("# Video Title\n")
    assert "- Source Platform: Youtube" in rendered
    assert "- Source URL: https://example.com/watch" in rendered
