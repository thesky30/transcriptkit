from pathlib import Path

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint
from transcriptkit.core.enums import LanguageOption
from transcriptkit.core.models import RenderedOutput
from transcriptkit.core.outputs import write_non_earnings_outputs
from transcriptkit.media.ffmpeg import probe_duration
from transcriptkit.media.normalizer import normalize_audio
from transcriptkit.sources.podcast_links import PodcastLinkResolver
from transcriptkit.sources.podcast_rss import HttpEnclosureDownloader, PodcastRssResolver
from transcriptkit.sources.url_downloader import MediaDownloader, YtDlpMediaDownloader
from transcriptkit.storage.base import StorageUploader
from transcriptkit.storage.tos_uploader import TosStorageUploader
from transcriptkit.structuring.deepseek_structurer import DeepSeekNonEarningsStructurer
from transcriptkit.structuring.non_earnings import build_non_earnings_document
from transcriptkit.transcription.base import Transcriber
from transcriptkit.transcription.openai_transcriber import OpenAITranscriber
from transcriptkit.transcription.volcengine_asr import VolcengineSeedAsrTranscriber
from transcriptkit.translation.base import Translator


def run_media_file_pipeline(
    input_path: Path,
    output_dir: Path,
    *,
    transcriber: Transcriber | None = None,
    source_title: str | None = None,
    source_platform: str = "local_file",
    source_type: str = "local_media",
    source_url: str | None = None,
    language_option: LanguageOption | str = LanguageOption.ORIGINAL,
    translator: Translator | None = None,
    use_cloud_asr: bool = True,
    storage_uploader: StorageUploader | None = None,
    url_transcriber: object | None = None,
    structurer: object | None = None,
) -> RenderedOutput:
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
    if use_cloud_asr and transcriber is None:
        uploaded = (storage_uploader or TosStorageUploader()).upload_for_asr(audio_path)
        try:
            transcript = (url_transcriber or VolcengineSeedAsrTranscriber()).transcribe_url(uploaded.url)
            document = (structurer or DeepSeekNonEarningsStructurer()).structure(
                transcript=transcript,
                input_path=source_path,
                duration_seconds=duration_seconds,
                title=source_title,
                platform=source_platform,
                source_type=source_type,
                source_url=source_url,
            )
        finally:
            uploaded.cleanup()
        return write_non_earnings_outputs(
            document,
            output_dir,
            language_option=language_option,
            translator=translator,
        )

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
    return write_non_earnings_outputs(
        document,
        output_dir,
        language_option=language_option,
        translator=translator,
    )


def run_media_url_pipeline(
    url: str,
    output_dir: Path,
    *,
    downloader: MediaDownloader | None = None,
    transcriber: Transcriber | None = None,
    language_option: LanguageOption | str = LanguageOption.ORIGINAL,
    translator: Translator | None = None,
    use_cloud_asr: bool = True,
    storage_uploader: StorageUploader | None = None,
    url_transcriber: object | None = None,
    structurer: object | None = None,
) -> RenderedOutput:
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
        language_option=language_option,
        translator=translator,
        use_cloud_asr=use_cloud_asr,
        storage_uploader=storage_uploader,
        url_transcriber=url_transcriber,
        structurer=structurer,
    )


def run_podcast_url_pipeline(
    url: str,
    output_dir: Path,
    *,
    link_resolver: PodcastLinkResolver | None = None,
    resolver: PodcastRssResolver | None = None,
    downloader: HttpEnclosureDownloader | None = None,
    transcriber: Transcriber | None = None,
    url_transcriber: object | None = None,
    structurer: object | None = None,
    use_cloud_asr: bool = True,
    language_option: LanguageOption | str = LanguageOption.ORIGINAL,
    translator: Translator | None = None,
) -> RenderedOutput:
    output_dir = output_dir.expanduser().resolve()
    feed = (link_resolver or PodcastLinkResolver()).resolve(url)
    episode = (resolver or PodcastRssResolver()).resolve_latest(feed.feed_url)
    if use_cloud_asr and downloader is None and transcriber is None:
        cloud_transcriber = url_transcriber or VolcengineSeedAsrTranscriber()
        cloud_structurer = structurer or DeepSeekNonEarningsStructurer()
        transcript = cloud_transcriber.transcribe_url(episode.enclosure_url)
        input_name = Path(episode.enclosure_url.split("?", 1)[0]).name or "podcast-audio.mp3"
        document = cloud_structurer.structure(
            transcript=transcript,
            input_path=Path(input_name),
            title=episode.title,
            platform="podcast_rss",
            source_type="podcast_rss",
            source_url=episode.source_url,
        )
        return write_non_earnings_outputs(
            document,
            output_dir,
            language_option=language_option,
            translator=translator,
        )

    downloaded = (downloader or HttpEnclosureDownloader()).download(episode, output_dir / "_downloads")
    return run_media_file_pipeline(
        downloaded.path,
        output_dir,
        transcriber=transcriber,
        source_title=downloaded.title,
        source_platform=downloaded.platform or "podcast_rss",
        source_type="podcast_rss",
        source_url=downloaded.source_url or url,
        language_option=language_option,
        translator=translator,
    )
