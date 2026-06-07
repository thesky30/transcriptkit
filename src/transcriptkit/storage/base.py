from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, Protocol


@dataclass(frozen=True)
class UploadedAudio:
    url: str
    bucket: str
    object_key: str
    expires_at: datetime
    cleanup: Callable[[], None] = lambda: None


class StorageUploader(Protocol):
    def upload_for_asr(self, audio_path: Path) -> UploadedAudio:
        """Upload local audio and return a temporary URL readable by ASR services."""
