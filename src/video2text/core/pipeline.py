from pathlib import Path

from video2text.core.errors import MediaProcessingError, RecoveryHint
from video2text.media.ffmpeg import probe_duration
from video2text.media.normalizer import normalize_audio
from video2text.rendering.filenames import build_output_filename
from video2text.rendering.markdown import render_non_earnings_markdown
from video2text.sources.podcast_rss import HttpEnclosureDownloader, PodcastRssResolver
from video2text.sources.url_downloader import MediaDownloader, YtDlpMediaDownloader
from video2text.structuring.non_earnings import build_non_earnings_document
from video2text.transcription.base import Transcriber
from video2text.transcription.openai_transcriber import OpenAITranscriber


def run_media_file_pipeline(
    input_path: Path,
    output_dir: Path,
    *,
    transcriber: Transcriber | None = None,
    source_title: str | None = None,
    source_platform: str = "local_file",
    source_type: str = "local_media",
    source_url: str | None = None,
) -> Path:
    source_path = input_path.expanduser().resolve()
    if not source_path.exists():
        raise MediaProcessingError(
            "Media file does not exist.",
            technical_detail=str(source_path),
            recovery=RecoveryHint(message="Choose an existing audio or video file.", action="choose_file"),
        )
    if not source_path.is_file():
        raise MediaProcessingError(
            "Media input is not a file.",
            technical_detail=str(source_path),
            recovery=RecoveryHint(message="Choose an audio or video file.", action="choose_file"),
        )

    output_dir = output_dir.expanduser().resolve()
    work_dir = output_dir / "_work"
    output_dir.mkdir(parents=True, exist_ok=True)

    duration_seconds = probe_duration(source_path)
    audio_path = normalize_audio(source_path, work_dir)
    transcript = (transcriber or OpenAITranscriber()).transcribe(audio_path)
    document = build_non_earnings_document(
        transcript=transcript,
        input_path=source_path,
        duration_seconds=duration_seconds,
        title=source_title,
        platform=source_platform,
        source_type=source_type,
        source_url=source_url,
    )
    rendered = render_non_earnings_markdown(document)

    output_path = output_dir / build_output_filename(
        document.metadata.title,
        document.metadata.language,
    )
    output_path.write_text(rendered, encoding="utf-8")
    return output_path


def run_media_url_pipeline(
    url: str,
    output_dir: Path,
    *,
    downloader: MediaDownloader | None = None,
    transcriber: Transcriber | None = None,
) -> Path:
    output_dir = output_dir.expanduser().resolve()
    downloaded = (downloader or YtDlpMediaDownloader()).download(url, output_dir / "_downloads")
    media_path = downloaded.path if hasattr(downloaded, "path") else Path(downloaded)
    return run_media_file_pipeline(
        media_path,
        output_dir,
        transcriber=transcriber,
        source_title=getattr(downloaded, "title", None),
        source_platform=getattr(downloaded, "platform", None) or "media_url",
        source_type="media_url",
        source_url=getattr(downloaded, "source_url", None) or url,
    )


def run_podcast_url_pipeline(
    url: str,
    output_dir: Path,
    *,
    resolver: PodcastRssResolver | None = None,
    downloader: HttpEnclosureDownloader | None = None,
    transcriber: Transcriber | None = None,
) -> Path:
    output_dir = output_dir.expanduser().resolve()
    episode = (resolver or PodcastRssResolver()).resolve_latest(url)
    downloaded = (downloader or HttpEnclosureDownloader()).download(episode, output_dir / "_downloads")
    return run_media_file_pipeline(
        downloaded.path,
        output_dir,
        transcriber=transcriber,
        source_title=downloaded.title,
        source_platform=downloaded.platform or "podcast_rss",
        source_type="podcast_rss",
        source_url=downloaded.source_url or url,
    )
