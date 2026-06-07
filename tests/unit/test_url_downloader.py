from pathlib import Path

import pytest

from transcriptkit.core.errors import MediaProcessingError
from transcriptkit.sources.url_downloader import YtDlpMediaDownloader


class FakeYdl:
    def __init__(self, options):
        self.options = options
        self.info = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def extract_info(self, url, download):
        assert url == "https://example.com/watch"
        assert download is True
        filepath = Path(self.options["paths"]["home"]) / "Video Title [abc123].mp4"
        filepath.write_bytes(b"video")
        self.info = {
            "title": "Video Title",
            "extractor_key": "Youtube",
            "webpage_url": url,
            "requested_downloads": [{"filepath": str(filepath)}],
        }
        return self.info


class FakeYdlMissingFile(FakeYdl):
    def extract_info(self, url, download):
        return {
            "title": "Missing",
            "requested_downloads": [{"filepath": str(Path(self.options["paths"]["home"]) / "missing.mp4")}],
        }


def test_yt_dlp_downloader_downloads_url_to_directory(tmp_path):
    downloader = YtDlpMediaDownloader(ydl_cls=FakeYdl)

    downloaded = downloader.download("https://example.com/watch", tmp_path)

    assert downloaded.path == tmp_path / "Video Title [abc123].mp4"
    assert downloaded.title == "Video Title"
    assert downloaded.platform == "Youtube"
    assert downloaded.source_url == "https://example.com/watch"


def test_yt_dlp_downloader_raises_when_downloaded_file_is_missing(tmp_path):
    downloader = YtDlpMediaDownloader(ydl_cls=FakeYdlMissingFile)

    with pytest.raises(MediaProcessingError, match="Downloaded media file was not found"):
        downloader.download("https://example.com/watch", tmp_path)
