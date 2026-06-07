from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from urllib.request import urlopen
from xml.etree import ElementTree

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint
from transcriptkit.rendering.filenames import slugify_title
from transcriptkit.sources.url_downloader import DownloadedMedia


@dataclass(frozen=True)
class ResolvedPodcastEpisode:
    title: str
    podcast_title: str | None
    enclosure_url: str
    source_url: str


class PodcastRssResolver:
    def __init__(self, *, fetcher: Callable[[str], bytes] | None = None) -> None:
        self.fetcher = fetcher or _fetch_url_bytes

    def resolve_latest(self, feed_url: str) -> ResolvedPodcastEpisode:
        try:
            root = ElementTree.fromstring(self.fetcher(feed_url))
        except ElementTree.ParseError as exc:
            raise MediaProcessingError(
                "Podcast feed could not be parsed.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Check that the URL is a podcast RSS feed.", action="choose_url"),
            ) from exc
        except Exception as exc:
            raise MediaProcessingError(
                "Podcast feed could not be fetched.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Check the RSS URL or network connection.", action="retry"),
            ) from exc

        channel = root.find("channel")
        if channel is None:
            channel = root
        podcast_title = _child_text(channel, "title")
        for item in channel.findall("item"):
            enclosure_url = _episode_enclosure_url(item)
            if enclosure_url:
                return ResolvedPodcastEpisode(
                    title=_child_text(item, "title") or podcast_title or "Podcast Episode",
                    podcast_title=podcast_title,
                    enclosure_url=enclosure_url,
                    source_url=feed_url,
                )

        raise MediaProcessingError(
            "Podcast feed does not contain an audio enclosure.",
            recovery=RecoveryHint(message="Choose a podcast RSS feed with downloadable audio.", action="choose_url"),
        )


class HttpEnclosureDownloader:
    def __init__(self, *, fetcher: Callable[[str], bytes] | None = None) -> None:
        self.fetcher = fetcher or _fetch_url_bytes

    def download(self, episode: ResolvedPodcastEpisode, download_dir: Path) -> DownloadedMedia:
        download_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(episode.enclosure_url.split("?", 1)[0]).suffix or ".mp3"
        output_path = download_dir / f"{slugify_title(episode.title)}{suffix}"
        try:
            output_path.write_bytes(self.fetcher(episode.enclosure_url))
        except Exception as exc:
            raise MediaProcessingError(
                "Podcast audio could not be downloaded.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Retry or choose another podcast episode.", action="retry"),
            ) from exc

        return DownloadedMedia(
            path=output_path,
            title=episode.title,
            platform="podcast_rss",
            source_url=episode.source_url,
        )


def _fetch_url_bytes(url: str) -> bytes:
    with urlopen(url, timeout=30) as response:
        return response.read()


def _child_text(element: ElementTree.Element, tag: str) -> str | None:
    child = element.find(tag)
    if child is None or child.text is None:
        return None
    text = child.text.strip()
    return text or None


def _episode_enclosure_url(item: ElementTree.Element) -> str | None:
    for enclosure in item.findall("enclosure"):
        url = enclosure.attrib.get("url")
        media_type = enclosure.attrib.get("type", "")
        if url and (not media_type or media_type.startswith("audio/")):
            return url
    return None
