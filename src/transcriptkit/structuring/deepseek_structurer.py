import json
import os
from pathlib import Path
from typing import Any

from openai import OpenAI

from transcriptkit.core.errors import RecoveryHint, RenderingError
from transcriptkit.core.models import Chapter, MediaMetadata, NonEarningsDocument, SummaryNotes, Transcript


class DeepSeekNonEarningsStructurer:
    def __init__(
        self,
        *,
        model: str | None = None,
        client: Any | None = None,
    ) -> None:
        self.model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.client = client

    def structure(
        self,
        *,
        transcript: Transcript,
        input_path: Path,
        duration_seconds: float | None = None,
        title: str | None = None,
        platform: str = "local_file",
        source_type: str = "local_media",
        source_url: str | None = None,
    ) -> NonEarningsDocument:
        if not os.getenv("DEEPSEEK_API_KEY") and self.client is None:
            raise RenderingError(
                "DEEPSEEK_API_KEY is not set.",
                recovery=RecoveryHint(
                    message="Set DEEPSEEK_API_KEY before running DeepSeek structuring.",
                    action="set_deepseek_api_key",
                ),
            )

        client = self.client or OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        )
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": _SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": _user_prompt(transcript.text, title or input_path.stem),
                    },
                ],
                response_format={"type": "json_object"},
            )
            payload = json.loads(response.choices[0].message.content)
        except Exception as exc:
            raise RenderingError(
                "DeepSeek structuring failed.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Retry or check the DeepSeek API response.", action="retry"),
            ) from exc

        document_title = title or input_path.stem
        chapters = [
            Chapter(
                title=str(item.get("title") or f"Part {index + 1}"),
                timestamp_range=item.get("timestamp_range"),
                summary=str(item.get("summary") or ""),
                key_points=[str(point) for point in item.get("key_points", [])],
                transcript=str(item.get("transcript") or ""),
            )
            for index, item in enumerate(payload.get("chapters", []))
            if isinstance(item, dict)
        ]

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
                one_sentence_summary=str(payload.get("one_sentence_summary") or ""),
                core_theme=str(payload.get("core_theme") or ""),
                key_takeaways=[str(item) for item in payload.get("key_takeaways", [])],
                important_arguments=[str(item) for item in payload.get("important_arguments", [])],
                examples=[str(item) for item in payload.get("examples", [])],
                entities=[str(item) for item in payload.get("entities", [])],
                notable_quotes=[str(item) for item in payload.get("notable_quotes", [])],
                open_questions=[str(item) for item in payload.get("open_questions", [])],
            ),
            chapters=chapters,
            full_transcript=transcript.text,
        )


_SYSTEM_PROMPT = """You convert transcripts into structured notes as strict json.
Return a json object with:
one_sentence_summary, core_theme, key_takeaways, important_arguments, examples,
entities, notable_quotes, open_questions, chapters.
Each chapter must contain title, timestamp_range, summary, key_points, transcript.
Preserve the transcript language unless the source clearly mixes languages.
Do not include markdown fences."""


def _user_prompt(transcript: str, title: str) -> str:
    return f"""Title: {title}

Transcript:
{transcript}

Return only valid json."""


def _content_type(path: Path) -> str:
    if path.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm", ".avi"}:
        return "video"
    return "audio"
