from pathlib import Path

from transcriptkit.core.models import MediaMetadata, NonEarningsDocument, SummaryNotes, Transcript
from transcriptkit.rendering.markdown import render_non_earnings_markdown
from transcriptkit.structuring.non_earnings import build_non_earnings_document


def test_render_non_earnings_markdown_contains_required_sections():
    document = build_non_earnings_document(
        transcript=Transcript(text="First idea. More detail.", language="en"),
        input_path=Path("sample.mp4"),
        duration_seconds=60,
    )

    rendered = render_non_earnings_markdown(document)

    assert rendered.startswith("# sample\n")
    assert "## Cover" in rendered
    assert "## Summary & Notes" in rendered
    assert "## Chapters" in rendered
    assert "## Full Transcript" in rendered
    assert "### Part 1 (00:00:00-00:01:00)" in rendered
    assert rendered.endswith("\n")
    assert not rendered.endswith("\n\n")


def test_render_non_earnings_markdown_matches_expected_shape():
    document = build_non_earnings_document(
        transcript=Transcript(text="First idea. More detail.", language="en"),
        input_path=Path("sample.mp4"),
        duration_seconds=60,
    )

    rendered = render_non_earnings_markdown(document)

    assert rendered == """# sample

## Cover

- Title: sample
- Source Platform: local_file
- Original File: sample.mp4
- Duration: 60.0 seconds
- Language: en
- Content Type: video

## Summary & Notes

### One-Sentence Summary

First idea.

### Core Theme

First idea.

### Key Takeaways

- First idea.

### Important Arguments and Evidence

- None identified.

### Examples / Stories / Cases

- None identified.

### Key Terms, People, Companies, Books, and Products

- None identified.

### Notable Quotes

- None identified.

### Open Questions / Unresolved Points

- None identified.

## Chapters

### Part 1 (00:00:00-00:01:00)

First idea.

- First idea.
- More detail.

## Full Transcript

### Part 1 (00:00:00-00:01:00)

First idea. More detail.
"""


def test_render_non_earnings_markdown_includes_source_url_when_present():
    document = NonEarningsDocument(
        metadata=MediaMetadata(
            original_path=Path("downloaded.mp4"),
            title="Video Title",
            platform="Youtube",
            source_url="https://example.com/watch",
        ),
        summary_notes=SummaryNotes(one_sentence_summary="Summary.", core_theme="Summary."),
        chapters=[],
        full_transcript="",
    )

    rendered = render_non_earnings_markdown(document)

    assert "- Source Platform: Youtube" in rendered
    assert "- Source URL: https://example.com/watch" in rendered
