from pathlib import Path

from video2text.core.models import Transcript
from video2text.core.pipeline import run_media_url_pipeline


class FakeDownloader:
    def __init__(self, media_path: Path) -> None:
        self.media_path = media_path
        self.calls: list[tuple[str, Path]] = []

    def download(self, url: str, download_dir: Path):
        self.calls.append((url, download_dir))
        self.media_path.parent.mkdir(parents=True, exist_ok=True)
        self.media_path.write_bytes(b"video")
        return self.media_path


class FakeTranscriber:
    def transcribe(self, audio_path: Path) -> Transcript:
        return Transcript(text="Downloaded transcript.", language="en")


def test_run_media_url_pipeline_downloads_then_runs_media_file_pipeline(tmp_path, monkeypatch):
    downloaded_media = tmp_path / "downloads" / "sample.mp4"
    downloader = FakeDownloader(downloaded_media)
    output_dir = tmp_path / "out"

    def fake_media_file_pipeline(input_path, output_dir_arg, transcriber=None):
        assert input_path == downloaded_media
        assert output_dir_arg == output_dir
        assert isinstance(transcriber, FakeTranscriber)
        output = output_dir / "sample.en.md"
        output_dir.mkdir(parents=True, exist_ok=True)
        output.write_text("# sample\n", encoding="utf-8")
        return output

    monkeypatch.setattr("video2text.core.pipeline.run_media_file_pipeline", fake_media_file_pipeline)

    output = run_media_url_pipeline(
        "https://example.com/watch",
        output_dir,
        downloader=downloader,
        transcriber=FakeTranscriber(),
    )

    assert output == output_dir / "sample.en.md"
    assert downloader.calls == [("https://example.com/watch", output_dir.resolve() / "_downloads")]
