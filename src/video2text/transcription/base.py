from pathlib import Path
from typing import Protocol

from video2text.core.models import Transcript


class Transcriber(Protocol):
    def transcribe(self, audio_path: Path) -> Transcript:
        """Transcribe an audio file."""

