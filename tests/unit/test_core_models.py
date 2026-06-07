from pathlib import Path

from transcriptkit.core.enums import InputType, LanguageOption, SourceMode
from transcriptkit.core.errors import RecoveryHint, TranscriptKitError
from transcriptkit.core.models import MediaInput, MediaMetadata, Transcript


def test_media_input_defaults_to_non_earnings_file():
    media_input = MediaInput(raw_value="sample.mp4")

    assert media_input.mode == SourceMode.NON_EARNINGS
    assert media_input.input_type == InputType.FILE
    assert media_input.language_option == LanguageOption.ORIGINAL_ONLY


def test_media_metadata_stores_local_file_fields():
    metadata = MediaMetadata(original_path=Path("sample.mp4"), title="Sample")

    assert metadata.platform == "local_file"
    assert metadata.source_type == "local_media"
    assert metadata.title == "Sample"


def test_transcript_stores_text_and_language():
    transcript = Transcript(text="Hello", language="en")

    assert transcript.text == "Hello"
    assert transcript.language == "en"


def test_transcriptkit_error_keeps_recovery_hint():
    err = TranscriptKitError(
        "Problem",
        recovery=RecoveryHint(message="Try another file.", action="choose_file"),
    )

    assert err.message == "Problem"
    assert err.recovery is not None
    assert err.recovery.action == "choose_file"

