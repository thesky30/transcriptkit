import pytest

from transcriptkit.core.errors import MediaProcessingError
from transcriptkit.sources.podcast_links import PodcastLinkResolver


def test_podcast_link_resolver_resolves_apple_podcasts_url_to_feed_url():
    def fake_fetcher(url: str) -> bytes:
        assert url == "https://itunes.apple.com/lookup?id=123456789"
        return b'{"resultCount":1,"results":[{"feedUrl":"https://feeds.example.com/show.xml"}]}'

    resolver = PodcastLinkResolver(fetcher=fake_fetcher)

    resolved = resolver.resolve("https://podcasts.apple.com/us/podcast/example/id123456789?i=987654321")

    assert resolved.feed_url == "https://feeds.example.com/show.xml"
    assert resolved.platform == "apple_podcasts"


def test_podcast_link_resolver_discovers_rss_link_from_html_page():
    html = b'<html><head><link rel="alternate" type="application/rss+xml" href="/feed.xml"></head></html>'
    resolver = PodcastLinkResolver(fetcher=lambda url: html)

    resolved = resolver.resolve("https://example.com/podcast")

    assert resolved.feed_url == "https://example.com/feed.xml"
    assert resolved.platform == "podcast_page"


def test_podcast_link_resolver_rejects_spotify_show_links():
    resolver = PodcastLinkResolver(fetcher=lambda url: b"")

    with pytest.raises(MediaProcessingError, match="Spotify podcast pages do not expose RSS feeds"):
        resolver.resolve("https://open.spotify.com/show/abc123")
