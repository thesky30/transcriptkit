from dataclasses import dataclass


@dataclass
class RecoveryHint:
    message: str
    action: str


class Video2TextError(Exception):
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


class MediaProcessingError(Video2TextError):
    pass


class TranscriptionError(Video2TextError):
    pass


class RenderingError(Video2TextError):
    pass


class TranslationError(Video2TextError):
    pass

