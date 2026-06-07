import pytest

from transcriptkit.core.errors import MediaProcessingError
from transcriptkit.sources.podcast_rss import (
    HttpEnclosureDownloader,
    PodcastRssResolver,
    ResolvedPodcastEpisode,
)


RSS_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Example Podcast</title>
    <item>
      <title>Episode One</title>
      <guid>episode-1</guid>
      <enclosure url="https://cdn.example.com/episode-one.mp3" type="audio/mpeg" length="123" />
    </item>
  </channel>
</rss>
"""


def test_podcast_rss_resolver_returns_first_episode_enclosure():
    resolver = PodcastRssResolver(fetcher=lambda url: RSS_XML)

    episode = resolver.resolve_latest("https://example.com/feed.xml")

    assert episode.title == "Episode One"
    assert episode.podcast_title == "Example Podcast"
    assert episode.enclosure_url == "https://cdn.example.com/episode-one.mp3"
    assert episode.source_url == "https://example.com/feed.xml"


def test_podcast_rss_resolver_raises_when_no_enclosure():
    resolver = PodcastRssResolver(fetcher=lambda url: b"<rss><channel><item><title>No audio</title></item></channel></rss>")

    with pytest.raises(MediaProcessingError, match="Podcast feed does not contain an audio enclosure"):
        resolver.resolve_latest("https://example.com/feed.xml")


def test_http_enclosure_downloader_downloads_audio(tmp_path):
    downloader = HttpEnclosureDownloader(fetcher=lambda url: b"audio bytes")
    episode = ResolvedPodcastEpisode(
        title="Episode One",
        podcast_title="Example Podcast",
        enclosure_url="https://cdn.example.com/episode-one.mp3",
        source_url="https://example.com/feed.xml",
    )

    downloaded = downloader.download(episode, tmp_path)

    assert downloaded.path == tmp_path / "episode-one.mp3"
    assert downloaded.path.read_bytes() == b"audio bytes"
    assert downloaded.title == "Episode One"
    assert downloaded.platform == "podcast_rss"
    assert downloaded.source_url == "https://example.com/feed.xml"
