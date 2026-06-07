from pathlib import Path

from video2text.core.models import Transcript
from video2text.rendering.markdown import render_non_earnings_markdown
from video2text.structuring.non_earnings import build_non_earnings_document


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

