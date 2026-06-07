import re
from pathlib import Path

from transcriptkit.core.models import (
    Chapter,
    MediaMetadata,
    NonEarningsDocument,
    SummaryNotes,
    Transcript,
)


def build_non_earnings_document(
    *,
    transcript: Transcript,
    input_path: Path,
    duration_seconds: float | None = None,
    title: str | None = None,
    platform: str = "local_file",
    source_type: str = "local_media",
    source_url: str | None = None,
) -> NonEarningsDocument:
    document_title = title or input_path.stem
    chunks = _chunk_transcript(transcript.text)
    chapters = [
        Chapter(
            title=f"Part {index + 1}",
            timestamp_range=_timestamp_range(index, len(chunks), duration_seconds),
            summary=_sentence_summary(chunk),
            key_points=_key_points(chunk),
            transcript=chunk,
        )
        for index, chunk in enumerate(chunks)
    ]
    first_summary = _sentence_summary(transcript.text)

    return NonEarningsDocument(
        metadata=MediaMetadata(
            original_path=input_path,
            title=document_title,
            duration_seconds=duration_seconds,
            language=transcript.language,
            content_type=_content_type(input_path),
            platform=platform,
            source_type=source_type,
            source_url=source_url,
        ),
        summary_notes=SummaryNotes(
            one_sentence_summary=first_summary,
            core_theme=first_summary,
            key_takeaways=[chapter.summary for chapter in chapters[:5] if chapter.summary],
        ),
        chapters=chapters,
        full_transcript=transcript.text,
    )


def _content_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".mp4", ".mov", ".mkv", ".webm", ".avi"}:
        return "video"
    return "audio"


def _chunk_transcript(text: str, *, target_chars: int = 1800) -> list[str]:
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n") if paragraph.strip()]
    if not paragraphs:
        stripped = text.strip()
        return [stripped] if stripped else [""]

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for paragraph in paragraphs:
        if current and current_len + len(paragraph) > target_chars:
            chunks.append("\n\n".join(current))
            current = []
            current_len = 0
        current.append(paragraph)
        current_len += len(paragraph)

    if current:
        chunks.append("\n\n".join(current))
    return chunks


def _sentence_summary(text: str) -> str:
    normalized = " ".join(text.strip().split())
    if not normalized:
        return "No transcript text was produced."
    match = re.search(r"(.+?[.?!\u3002\uff1f\uff01])(?:\s|$)", normalized)
    if match:
        return match.group(1).strip()
    return normalized[:240]


def _key_points(text: str) -> list[str]:
    sentences = []
    normalized = " ".join(text.strip().split())
    for sentence in re.split(r"(?<=[.?!\u3002\uff1f\uff01])\s+", normalized):
        clean = sentence.strip(" .?!\u3002\uff1f\uff01")
        if clean:
            sentences.append(clean + ".")
        if len(sentences) == 3:
            break
    return sentences


def _timestamp_range(index: int, total: int, duration_seconds: float | None) -> str | None:
    if duration_seconds is None or total <= 0:
        return None
    start = duration_seconds * index / total
    end = duration_seconds * (index + 1) / total
    return f"{_format_timestamp(start)}-{_format_timestamp(end)}"


def _format_timestamp(seconds: float) -> str:
    total = int(round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
