from pathlib import Path

from transcriptkit.core.models import Transcript
from transcriptkit.structuring.non_earnings import build_non_earnings_document


def test_build_non_earnings_document_creates_chapters_and_timestamps():
    transcript = Transcript(
        text="First idea. More detail.\n\nSecond idea. More detail.\n\nThird idea. More detail.",
        language="en",
    )

    document = build_non_earnings_document(
        transcript=transcript,
        input_path=Path("sample.mp4"),
        duration_seconds=90,
    )

    assert document.metadata.title == "sample"
    assert document.metadata.content_type == "video"
    assert document.chapters[0].timestamp_range == "00:00:00-00:01:30"
    assert "First idea." in document.full_transcript


def test_build_non_earnings_document_handles_empty_transcript():
    document = build_non_earnings_document(
        transcript=Transcript(text="", language="en"),
        input_path=Path("sample.mp3"),
    )

    assert document.summary_notes.one_sentence_summary == "No transcript text was produced."
    assert document.chapters[0].transcript == ""

