from pathlib import Path

from transcriptkit.core.models import Transcript
from transcriptkit.core.pipeline import run_media_url_pipeline
from transcriptkit.sources.url_downloader import DownloadedMedia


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


class FakeUploader:
    def __init__(self):
        self.paths: list[Path] = []

    def upload_for_asr(self, audio_path: Path):
        class Uploaded:
            url = "https://signed.example.com/downloaded.mp3"

            def cleanup(self):
                pass

        self.paths.append(audio_path)
        return Uploaded()


class FakeUrlTranscriber:
    def __init__(self):
        self.urls = []

    def transcribe_url(self, audio_url):
        self.urls.append(audio_url)
        return Transcript(text="视频云端转写。", language="zh")


class FakeStructurer:
    def structure(self, **kwargs):
        from transcriptkit.structuring.non_earnings import build_non_earnings_document

        return build_non_earnings_document(**kwargs)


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
        use_cloud_asr=True,
        storage_uploader=None,
        url_transcriber=None,
        structurer=None,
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
        assert use_cloud_asr is True
        assert storage_uploader is None
        assert url_transcriber is None
        assert structurer is None
        from transcriptkit.core.models import RenderedOutput

        output = output_dir / "sample.en.md"
        output_dir.mkdir(parents=True, exist_ok=True)
        output.write_text("# sample\n", encoding="utf-8")
        return RenderedOutput(primary_file=output)

    monkeypatch.setattr("transcriptkit.core.pipeline.run_media_file_pipeline", fake_media_file_pipeline)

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

    monkeypatch.setattr("transcriptkit.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "downloaded.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("transcriptkit.core.pipeline.normalize_audio", fake_normalize_audio)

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


def test_run_media_url_pipeline_can_use_cloud_asr_after_download(tmp_path, monkeypatch):
    downloaded_media = tmp_path / "downloaded.mp4"
    output_dir = tmp_path / "out"
    downloader = FakeDownloader(downloaded_media, title="Video Title")
    uploader = FakeUploader()
    url_transcriber = FakeUrlTranscriber()

    monkeypatch.setattr("transcriptkit.core.pipeline.probe_duration", lambda path: 60.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "downloaded.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("transcriptkit.core.pipeline.normalize_audio", fake_normalize_audio)

    output = run_media_url_pipeline(
        "https://example.com/watch",
        output_dir,
        downloader=downloader,
        use_cloud_asr=True,
        storage_uploader=uploader,
        url_transcriber=url_transcriber,
        structurer=FakeStructurer(),
    )

    assert uploader.paths == [output_dir.resolve() / "_work" / "downloaded.normalized.mp3"]
    assert url_transcriber.urls == ["https://signed.example.com/downloaded.mp3"]
    assert output.primary_file.name == "video-title.zh.md"
