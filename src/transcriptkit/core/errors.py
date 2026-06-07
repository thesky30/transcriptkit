from dataclasses import dataclass


@dataclass
class RecoveryHint:
    message: str
    action: str


class TranscriptKitError(Exception):
    def __init__(
        self,
        message: str,
        *,
        technical_detail: str | None = None,
        recovery: RecoveryHint | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.technical_detail = technical_detail
        self.recovery = recovery


class MediaProcessingError(TranscriptKitError):
    pass


class TranscriptionError(TranscriptKitError):
    pass


class RenderingError(TranscriptKitError):
    pass


class TranslationError(TranscriptKitError):
    pass

