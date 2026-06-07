import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Callable
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint


@dataclass(frozen=True)
class ResolvedPodcastFeed:
    feed_url: str
    platform: str
    source_url: str


class PodcastLinkResolver:
    def __init__(self, *, fetcher: Callable[[str], bytes] | None = None) -> None:
        self.fetcher = fetcher or _fetch_url_bytes

    def resolve(self, url: str) -> ResolvedPodcastFeed:
        parsed = urlparse(url)
        hostname = parsed.hostname or ""

        if _looks_like_rss_url(url):
            return ResolvedPodcastFeed(feed_url=url, platform="podcast_rss", source_url=url)
        if "podcasts.apple.com" in hostname:
            return self._resolve_apple(url)
        if hostname == "open.spotify.com" and parsed.path.startswith("/show/"):
            raise MediaProcessingError(
                "Spotify podcast pages do not expose RSS feeds.",
                recovery=RecoveryHint(
                    message="Use the show's RSS feed URL if the publisher provides one.",
                    action="choose_url",
                ),
            )
        return self._discover_html_feed(url)

    def _resolve_apple(self, url: str) -> ResolvedPodcastFeed:
        match = re.search(r"/id(\d+)", url)
        if not match:
            raise MediaProcessingError(
                "Apple Podcasts URL does not contain a podcast id.",
                recovery=RecoveryHint(message="Copy the full Apple Podcasts show URL.", action="choose_url"),
            )

        lookup_url = f"https://itunes.apple.com/lookup?id={match.group(1)}"
        try:
            payload = json.loads(self.fetcher(lookup_url).decode("utf-8"))
        except Exception as exc:
            raise MediaProcessingError(
                "Apple Podcasts lookup failed.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Retry or use the podcast RSS URL directly.", action="retry"),
            ) from exc

        for result in payload.get("results", []):
            feed_url = result.get("feedUrl")
            if feed_url:
                return ResolvedPodcastFeed(feed_url=feed_url, platform="apple_podcasts", source_url=url)

        raise MediaProcessingError(
            "Apple Podcasts lookup did not return an RSS feed.",
            recovery=RecoveryHint(message="Use the podcast RSS URL directly.", action="choose_url"),
        )

    def _discover_html_feed(self, url: str) -> ResolvedPodcastFeed:
        try:
            html = self.fetcher(url).decode("utf-8", errors="ignore")
        except Exception as exc:
            raise MediaProcessingError(
                "Podcast page could not be fetched.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Use the podcast RSS URL directly.", action="choose_url"),
            ) from exc

        parser = _FeedLinkParser()
        parser.feed(html)
        if parser.feed_href:
            return ResolvedPodcastFeed(
                feed_url=urljoin(url, parser.feed_href),
                platform="podcast_page",
                source_url=url,
            )

        raise MediaProcessingError(
            "Podcast page does not expose an RSS feed link.",
            recovery=RecoveryHint(message="Use the podcast RSS URL directly.", action="choose_url"),
        )


class _FeedLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.feed_href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "link" or self.feed_href:
            return
        values = {key.lower(): value or "" for key, value in attrs}
        rel = values.get("rel", "").lower()
        media_type = values.get("type", "").lower()
        href = values.get("href")
        if "alternate" in rel and href and media_type in {
            "application/rss+xml",
            "application/atom+xml",
            "text/xml",
            "application/xml",
        }:
            self.feed_href = href


def _looks_like_rss_url(url: str) -> bool:
    path = urlparse(url).path.lower()
    return path.endswith((".xml", ".rss")) or path.rstrip("/").endswith(("/rss", "/feed"))


def _fetch_url_bytes(url: str) -> bytes:
    with urlopen(url, timeout=30) as response:
        return response.read()
