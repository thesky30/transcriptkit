from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint


@dataclass(frozen=True)
class DownloadedMedia:
    path: Path
    title: str | None = None
    platform: str | None = None
    source_url: str | None = None


class MediaDownloader(Protocol):
    def download(self, url: str, download_dir: Path) -> DownloadedMedia | Path:
        """Download a media URL into a local file."""


class YtDlpMediaDownloader:
    def __init__(self, *, ydl_cls: Any | None = None) -> None:
        self.ydl_cls = ydl_cls

    def download(self, url: str, download_dir: Path) -> DownloadedMedia:
        download_dir.mkdir(parents=True, exist_ok=True)
        options = {
            "format": "bestaudio/best",
            "noplaylist": True,
            "outtmpl": "%(title).200B [%(id)s].%(ext)s",
            "paths": {"home": str(download_dir)},
            "quiet": True,
            "no_warnings": True,
        }

        ydl_cls = self.ydl_cls or _load_yt_dlp()
        try:
            with ydl_cls(options) as ydl:
                info = ydl.extract_info(url, download=True)
                media_path = _downloaded_path(info, ydl)
        except MediaProcessingError:
            raise
        except Exception as exc:
            raise MediaProcessingError(
                "Unable to download media URL.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Check the URL or try another link.", action="choose_url"),
            ) from exc

        if media_path is None or not media_path.exists():
            raise MediaProcessingError(
                "Downloaded media file was not found.",
                technical_detail=str(media_path) if media_path is not None else "missing filepath",
                recovery=RecoveryHint(message="Retry the download or try another link.", action="retry"),
            )

        return DownloadedMedia(
            path=media_path,
            title=info.get("title") if isinstance(info, dict) else None,
            platform=info.get("extractor_key") if isinstance(info, dict) else None,
            source_url=info.get("webpage_url", url) if isinstance(info, dict) else url,
        )


def _load_yt_dlp() -> Any:
    try:
        from yt_dlp import YoutubeDL
    except ImportError as exc:
        raise MediaProcessingError(
            "yt-dlp is not installed.",
            recovery=RecoveryHint(message='Install dependencies with python -m pip install -e ".[dev]".', action="install"),
        ) from exc
    return YoutubeDL


def _downloaded_path(info: Any, ydl: Any) -> Path | None:
    if not isinstance(info, dict):
        return None

    for requested in info.get("requested_downloads") or []:
        filepath = requested.get("filepath") if isinstance(requested, dict) else None
        if filepath:
            return Path(filepath)

    for key in ("filepath", "_filename"):
        if info.get(key):
            return Path(info[key])

    if hasattr(ydl, "prepare_filename"):
        prepared = ydl.prepare_filename(info)
        return Path(prepared) if prepared else None
    return None
