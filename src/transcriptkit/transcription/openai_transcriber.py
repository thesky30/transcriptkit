import os
from pathlib import Path
from typing import Any

from openai import OpenAI

from transcriptkit.core.errors import RecoveryHint, TranscriptionError
from transcriptkit.core.models import Transcript


MAX_TRANSCRIPTION_UPLOAD_BYTES = 25 * 1024 * 1024


class OpenAITranscriber:
    def __init__(self, *, model: str = "gpt-4o-mini-transcribe", client: Any | None = None) -> None:
        self.model = model
        self.client = client

    def transcribe(self, audio_path: Path) -> Transcript:
        if not os.getenv("OPENAI_API_KEY") and self.client is None:
            raise TranscriptionError(
                "OPENAI_API_KEY is not set.",
                recovery=RecoveryHint(
                    message="Set OPENAI_API_KEY before running transcription.",
                    action="set_openai_api_key",
                ),
            )

        if not audio_path.exists():
            raise TranscriptionError(
                "Audio file does not exist.",
                technical_detail=str(audio_path),
                recovery=RecoveryHint(message="Try normalizing the media again.", action="retry"),
            )

        size = audio_path.stat().st_size
        if size > MAX_TRANSCRIPTION_UPLOAD_BYTES:
            raise TranscriptionError(
                "Audio file is too large for transcription upload.",
                technical_detail=f"{size} bytes",
                recovery=RecoveryHint(
                    message="Use a shorter file or lower bitrate audio.",
                    action="reduce_audio_size",
                ),
            )

        client = self.client or OpenAI()
        try:
            with audio_path.open("rb") as audio_file:
                result = client.audio.transcriptions.create(
                    model=self.model,
                    file=audio_file,
                    response_format="text",
                )
        except Exception as exc:
            raise TranscriptionError(
                "OpenAI transcription failed.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Retry or check your OpenAI account.", action="retry"),
            ) from exc

        text = result if isinstance(result, str) else getattr(result, "text", str(result))
        return Transcript(text=text.strip(), language="en")

