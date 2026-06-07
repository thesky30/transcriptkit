from pathlib import Path
from typing import Protocol

from transcriptkit.core.models import Transcript


class Transcriber(Protocol):
    def transcribe(self, audio_path: Path) -> Transcript:
        """Transcribe an audio file."""

