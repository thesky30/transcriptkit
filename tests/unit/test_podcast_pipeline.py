from pathlib import Path

from video2text.core.models import Transcript
from video2text.core.pipeline import run_podcast_url_pipeline
from video2text.sources.podcast_rss import ResolvedPodcastEpisode
from video2text.sources.url_downloader import DownloadedMedia


class FakeResolver:
    def resolve_latest(self, url: str) -> ResolvedPodcastEpisode:
        assert url == "https://example.com/feed.xml"
        return ResolvedPodcastEpisode(
            title="Episode One",
            podcast_title="Example Podcast",
            enclosure_url="https://cdn.example.com/episode-one.mp3",
            source_url=url,
        )


class FakeDownloader:
    def __init__(self, media_path: Path) -> None:
        self.media_path = media_path
        self.download_dirs: list[Path] = []

    def download(self, episode: ResolvedPodcastEpisode, download_dir: Path) -> DownloadedMedia:
        self.download_dirs.append(download_dir)
        self.media_path.parent.mkdir(parents=True, exist_ok=True)
        self.media_path.write_bytes(b"audio")
        return DownloadedMedia(
            path=self.media_path,
            title=episode.title,
            platform="podcast_rss",
            source_url=episode.source_url,
        )


class FakeTranscriber:
    def transcribe(self, audio_path: Path) -> Transcript:
        return Transcript(text="Podcast transcript.", language="en")


def test_run_podcast_url_pipeline_resolves_downloads_and_renders_metadata(tmp_path, monkeypatch):
    media_path = tmp_path / "downloads" / "episode-one.mp3"
    output_dir = tmp_path / "out"
    downloader = FakeDownloader(media_path)

    monkeypatch.setattr("video2text.core.pipeline.probe_duration", lambda path: 120.0)

    def fake_normalize_audio(input_path, work_dir):
        audio = work_dir / "episode-one.normalized.mp3"
        work_dir.mkdir(parents=True, exist_ok=True)
        audio.write_bytes(b"audio")
        return audio

    monkeypatch.setattr("video2text.core.pipeline.normalize_audio", fake_normalize_audio)

    output = run_podcast_url_pipeline(
        "https://example.com/feed.xml",
        output_dir,
        resolver=FakeResolver(),
        downloader=downloader,
        transcriber=FakeTranscriber(),
    )

    rendered = output.read_text(encoding="utf-8")
    assert output.name == "episode-one.en.md"
    assert rendered.startswith("# Episode One\n")
    assert "- Source Platform: podcast_rss" in rendered
    assert "- Source URL: https://example.com/feed.xml" in rendered
    assert downloader.download_dirs == [output_dir.resolve() / "_downloads"]
