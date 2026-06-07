# TranscriptKit Phase 1 Earnings PDF Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first working vertical slice: Earnings Call transcript PDF input to structured Markdown output.

**Architecture:** Implement a modular Python package with typed models, a deterministic Earnings Call PDF parser, a Markdown renderer, and a thin CLI. This phase avoids speech-to-text, RSS, yt-dlp, Spotify, Xiaoyuzhou, and web UI so the first slice is testable and useful with the provided NVDA transcript PDF style.

**Tech Stack:** Python 3.11+, pytest, pydantic, pypdf, Jinja2, Typer.

---

## Scope

This plan implements:

- Python package skeleton under `src/transcriptkit`.
- Core enums, models, and recoverable errors.
- Filename rules for `.en.md` and `.zh.md` style outputs.
- Earnings Call PDF text extraction.
- Deterministic parser for FactSet/CallStreet-style transcripts.
- Earnings Call Markdown rendering.
- CLI command for `earnings-pdf`.
- Tests for all implemented behavior.

This plan does not implement:

- Non-Earnings Call pipeline.
- Transcription backend.
- YouTube/Bilibili downloading.
- RSS, Apple Podcasts, Xiaoyuzhou, or Spotify resolution.
- Chinese translation generation.
- PDF/DOCX export.

## File Structure

```text
transcriptkit/
  pyproject.toml
  README.md
  src/
    transcriptkit/
      __init__.py
      app/
        __init__.py
        cli.py
      core/
        __init__.py
        enums.py
        errors.py
        models.py
        pipeline.py
      parsing/
        __init__.py
        earnings_parser.py
        pdf_parser.py
      rendering/
        __init__.py
        filenames.py
        markdown.py
        templates/
          earnings_call.md.j2
      storage/
        __init__.py
        workspace.py
  tests/
    unit/
      test_filenames.py
      test_earnings_parser.py
      test_markdown_renderer.py
    integration/
      test_earnings_pdf_pipeline.py
    fixtures/
      earnings_call_sample.txt
```

## Task 1: Project Skeleton and Dependencies

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `src/transcriptkit/__init__.py`
- Create: `src/transcriptkit/app/__init__.py`
- Create: `src/transcriptkit/core/__init__.py`
- Create: `src/transcriptkit/parsing/__init__.py`
- Create: `src/transcriptkit/rendering/__init__.py`
- Create: `src/transcriptkit/storage/__init__.py`

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[project]
name = "transcriptkit"
version = "0.1.0"
description = "Convert earnings calls, podcasts, videos, and audio into structured transcript reports."
requires-python = ">=3.11"
dependencies = [
  "jinja2>=3.1.0",
  "pydantic>=2.7.0",
  "pypdf>=4.2.0",
  "typer>=0.12.0",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.2.0",
  "ruff>=0.5.0",
]

[project.scripts]
transcriptkit = "transcriptkit.app.cli:app"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]

[tool.ruff]
line-length = 100
target-version = "py311"
```

- [ ] **Step 2: Create `README.md`**

```markdown
# TranscriptKit

TranscriptKit converts earnings call transcripts, podcasts, videos, and local media into structured transcript reports.

Phase 1 supports Earnings Call transcript PDFs and renders structured Markdown.

## Development

```powershell
python -m pip install -e ".[dev]"
pytest
```
```

- [ ] **Step 3: Create package marker files**

Create empty files:

```text
src/transcriptkit/__init__.py
src/transcriptkit/app/__init__.py
src/transcriptkit/core/__init__.py
src/transcriptkit/parsing/__init__.py
src/transcriptkit/rendering/__init__.py
src/transcriptkit/storage/__init__.py
```

- [ ] **Step 4: Install development dependencies**

Run:

```powershell
python -m pip install -e ".[dev]"
```

Expected: command exits with code `0`.

- [ ] **Step 5: Run the empty test suite**

Run:

```powershell
pytest -q
```

Expected: pytest reports no tests collected or passes without import errors.

- [ ] **Step 6: Commit**

```powershell
git add pyproject.toml README.md src/transcriptkit
git commit -m "chore: scaffold python package"
```

## Task 2: Core Enums, Errors, and Models

**Files:**
- Create: `src/transcriptkit/core/enums.py`
- Create: `src/transcriptkit/core/errors.py`
- Create: `src/transcriptkit/core/models.py`
- Test: `tests/unit/test_models.py`

- [ ] **Step 1: Write model tests**

Create `tests/unit/test_models.py`:

```python
from transcriptkit.core.enums import InputType, LanguageOption, SourceMode, SourceKind
from transcriptkit.core.models import SourceInput, SourceMetadata, ResolvedSource


def test_source_input_accepts_earnings_pdf_file():
    source = SourceInput(
        mode=SourceMode.EARNINGS_CALL,
        input_type=InputType.FILE,
        raw_value="sample.pdf",
        language_option=LanguageOption.ORIGINAL_ONLY,
    )

    assert source.mode == SourceMode.EARNINGS_CALL
    assert source.raw_value == "sample.pdf"


def test_resolved_source_requires_content_reference():
    metadata = SourceMetadata(
        mode=SourceMode.EARNINGS_CALL,
        source_type="pdf",
        platform="local",
        filename="sample.pdf",
        title="Sample Earnings Call",
        language="en",
    )

    resolved = ResolvedSource(
        metadata=metadata,
        source_kind=SourceKind.PDF_TRANSCRIPT,
        transcript_text="Operator: Welcome.",
    )

    assert resolved.transcript_text == "Operator: Welcome."
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/unit/test_models.py -q
```

Expected: FAIL with `ModuleNotFoundError` or missing model names.

- [ ] **Step 3: Implement enums**

Create `src/transcriptkit/core/enums.py`:

```python
from enum import StrEnum


class SourceMode(StrEnum):
    EARNINGS_CALL = "earnings_call"
    NON_EARNINGS = "non_earnings"


class InputType(StrEnum):
    URL = "url"
    FILE = "file"


class LanguageOption(StrEnum):
    ORIGINAL_ONLY = "original_only"
    ORIGINAL_PLUS_ZH = "original_plus_zh"
    ZH_ONLY = "zh_only"


class SourceKind(StrEnum):
    PDF_TRANSCRIPT = "pdf_transcript"
    HTML_TRANSCRIPT = "html_transcript"
    RSS_AUDIO = "rss_audio"
    YOUTUBE_VIDEO = "youtube_video"
    BILIBILI_VIDEO = "bilibili_video"
    LOCAL_MEDIA = "local_media"
    LOCAL_TRANSCRIPT = "local_transcript"
```

- [ ] **Step 4: Implement errors**

Create `src/transcriptkit/core/errors.py`:

```python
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
        platform: str | None = None,
        recovery: RecoveryHint | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.technical_detail = technical_detail
        self.platform = platform
        self.recovery = recovery


class PdfExtractionError(TranscriptKitError):
    pass


class RenderingError(TranscriptKitError):
    pass


class SourceResolutionError(TranscriptKitError):
    pass
```

- [ ] **Step 5: Implement models**

Create `src/transcriptkit/core/models.py`:

```python
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator

from transcriptkit.core.enums import InputType, LanguageOption, SourceKind, SourceMode


class SourceInput(BaseModel):
    mode: SourceMode
    input_type: InputType
    raw_value: str
    language_option: LanguageOption = LanguageOption.ORIGINAL_ONLY


class SourceMetadata(BaseModel):
    mode: SourceMode
    source_type: str
    platform: str
    original_url: str | None = None
    filename: str | None = None
    title: str
    creator: str | None = None
    company: str | None = None
    ticker: str | None = None
    event_name: str | None = None
    fiscal_period: str | None = None
    date: str | None = None
    duration: str | None = None
    language: str = "en"


class ResolvedSource(BaseModel):
    metadata: SourceMetadata
    source_kind: SourceKind
    transcript_text: str | None = None
    media_url: str | None = None
    media_file: Path | None = None
    auxiliary_files: list[Path] = Field(default_factory=list)

    model_config = ConfigDict(arbitrary_types_allowed=True)

    @model_validator(mode="after")
    def require_content_reference(self) -> "ResolvedSource":
        if not (self.transcript_text or self.media_url or self.media_file):
            raise ValueError("ResolvedSource requires transcript_text, media_url, or media_file")
        return self


class Participant(BaseModel):
    name: str
    title: str | None = None
    company: str | None = None
    firm: str | None = None
    role: str | None = None


class SpeakerBlock(BaseModel):
    speaker: str
    title: str | None = None
    text: str


class QaPair(BaseModel):
    analyst_name: str | None = None
    analyst_firm: str | None = None
    question_topic: str | None = None
    question: str
    responder_names: list[str] = Field(default_factory=list)
    answer_summary: str | None = None
    answer: str


class EarningsCallDocument(BaseModel):
    metadata: SourceMetadata
    corporate_participants: list[Participant] = Field(default_factory=list)
    other_participants: list[Participant] = Field(default_factory=list)
    management_discussion: list[SpeakerBlock] = Field(default_factory=list)
    qa_pairs: list[QaPair] = Field(default_factory=list)
    closing_remarks: str | None = None
    disclaimer: str | None = None
    raw_text: str


class EarningsCallSummary(BaseModel):
    one_sentence_conclusion: str
    key_takeaways: list[str] = Field(default_factory=list)
    key_financial_numbers: list[str] = Field(default_factory=list)
    guidance_or_outlook: list[str] = Field(default_factory=list)
    management_statements: list[str] = Field(default_factory=list)
    analyst_concerns: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    notable_quotes: list[str] = Field(default_factory=list)


class StructuredEarningsCallDocument(BaseModel):
    document: EarningsCallDocument
    summary: EarningsCallSummary
```

- [ ] **Step 6: Run model tests**

Run:

```powershell
pytest tests/unit/test_models.py -q
```

Expected: PASS.

- [ ] **Step 7: Commit**

```powershell
git add src/transcriptkit/core tests/unit/test_models.py
git commit -m "feat: add core data models"
```

## Task 3: Filename Rules

**Files:**
- Create: `src/transcriptkit/rendering/filenames.py`
- Test: `tests/unit/test_filenames.py`

- [ ] **Step 1: Write filename tests**

Create `tests/unit/test_filenames.py`:

```python
from transcriptkit.core.enums import LanguageOption
from transcriptkit.rendering.filenames import build_output_filenames, slugify_title


def test_slugify_title_removes_unsafe_characters():
    assert slugify_title("NVIDIA Corp. (NVDA): Q1 2027 Earnings Call") == (
        "nvidia-corp-nvda-q1-2027-earnings-call"
    )


def test_original_only_english_returns_en_file():
    assert build_output_filenames("NVIDIA Call", "en", LanguageOption.ORIGINAL_ONLY) == [
        "nvidia-call.en.md"
    ]


def test_original_plus_zh_returns_two_files():
    assert build_output_filenames("NVIDIA Call", "en", LanguageOption.ORIGINAL_PLUS_ZH) == [
        "nvidia-call.en.md",
        "nvidia-call.zh.md",
    ]


def test_zh_only_returns_zh_file():
    assert build_output_filenames("NVIDIA Call", "en", LanguageOption.ZH_ONLY) == [
        "nvidia-call.zh.md"
    ]
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/unit/test_filenames.py -q
```

Expected: FAIL because `transcriptkit.rendering.filenames` does not exist.

- [ ] **Step 3: Implement filename helpers**

Create `src/transcriptkit/rendering/filenames.py`:

```python
import re

from transcriptkit.core.enums import LanguageOption


def slugify_title(title: str) -> str:
    lowered = title.lower()
    asciiish = re.sub(r"[^a-z0-9]+", "-", lowered)
    compact = re.sub(r"-+", "-", asciiish).strip("-")
    return compact or "untitled"


def build_output_filenames(
    title: str,
    source_language: str,
    language_option: LanguageOption,
) -> list[str]:
    slug = slugify_title(title)

    if source_language.lower().startswith("zh"):
        return [f"{slug}.zh.md"]

    if language_option == LanguageOption.ORIGINAL_PLUS_ZH:
        return [f"{slug}.en.md", f"{slug}.zh.md"]

    if language_option == LanguageOption.ZH_ONLY:
        return [f"{slug}.zh.md"]

    return [f"{slug}.en.md"]
```

- [ ] **Step 4: Run filename tests**

Run:

```powershell
pytest tests/unit/test_filenames.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add src/transcriptkit/rendering/filenames.py tests/unit/test_filenames.py
git commit -m "feat: add output filename rules"
```

## Task 4: Earnings Call Sample Fixture and Parser

**Files:**
- Create: `tests/fixtures/earnings_call_sample.txt`
- Create: `src/transcriptkit/parsing/earnings_parser.py`
- Test: `tests/unit/test_earnings_parser.py`

- [ ] **Step 1: Create sample fixture**

Create `tests/fixtures/earnings_call_sample.txt`:

```text
Corrected Transcript

20-May-2026

NVIDIA Corp. (NVDA)
Q1 2027 Earnings Call

CORPORATE PARTICIPANTS
Toshiya Hari
Vice President-Investor Relations & Strategic Finance, NVIDIA Corp.
Colette M. Kress
Chief Financial Officer & Executive Vice President, NVIDIA Corp.
Jen Hsun Huang
Co-Founder, President, Chief Executive Officer & Director, NVIDIA Corp.

OTHER PARTICIPANTS
Joseph Moore
Analyst, Morgan Stanley & Co. LLC

MANAGEMENT DISCUSSION SECTION
Operator: Good afternoon. Welcome to NVIDIA's First Quarter Earnings Call.

Toshiya Hari
Vice President-Investor Relations & Strategic Finance, NVIDIA Corp.
Thank you, and good afternoon, everyone. Welcome to NVIDIA's conference call for the first quarter of fiscal 2027.

Colette M. Kress
Chief Financial Officer & Executive Vice President, NVIDIA Corp.
Total revenue of $82 billion was up 85% year-over-year and 20% sequentially.

QUESTION AND ANSWER SECTION
Operator: Your first question comes from Joseph Moore with Morgan Stanley. Your line is open.

Joseph Moore
Analyst, Morgan Stanley & Co. LLC
Great. What drove the change in segmentation?

Jen Hsun Huang
Co-Founder, President, Chief Executive Officer & Director, NVIDIA Corp.
The segmentation reflects our current and future growth drivers.

Operator: There are no further questions at this time.

Disclaimer
The information herein is based on sources we believe to be reliable.
```

- [ ] **Step 2: Write parser tests**

Create `tests/unit/test_earnings_parser.py`:

```python
from pathlib import Path

from transcriptkit.parsing.earnings_parser import parse_earnings_call_text


FIXTURE = Path("tests/fixtures/earnings_call_sample.txt")


def test_parse_metadata_from_earnings_text():
    document = parse_earnings_call_text(FIXTURE.read_text(encoding="utf-8"), filename="sample.pdf")

    assert document.metadata.company == "NVIDIA Corp."
    assert document.metadata.ticker == "NVDA"
    assert document.metadata.fiscal_period == "Q1 2027"
    assert document.metadata.event_name == "Q1 2027 Earnings Call"
    assert document.metadata.date == "20-May-2026"


def test_parse_participants():
    document = parse_earnings_call_text(FIXTURE.read_text(encoding="utf-8"), filename="sample.pdf")

    assert document.corporate_participants[0].name == "Toshiya Hari"
    assert document.corporate_participants[0].company == "NVIDIA Corp."
    assert document.other_participants[0].name == "Joseph Moore"
    assert document.other_participants[0].firm == "Morgan Stanley & Co. LLC"


def test_parse_management_and_qa_sections():
    document = parse_earnings_call_text(FIXTURE.read_text(encoding="utf-8"), filename="sample.pdf")

    assert document.management_discussion[0].speaker == "Operator"
    assert "Welcome to NVIDIA" in document.management_discussion[0].text
    assert document.qa_pairs[0].analyst_name == "Joseph Moore"
    assert "segmentation" in document.qa_pairs[0].question
    assert "growth drivers" in document.qa_pairs[0].answer
    assert document.disclaimer is not None
```

- [ ] **Step 3: Run tests to verify failure**

Run:

```powershell
pytest tests/unit/test_earnings_parser.py -q
```

Expected: FAIL because `parse_earnings_call_text` does not exist.

- [ ] **Step 4: Implement earnings parser**

Create `src/transcriptkit/parsing/earnings_parser.py`:

```python
import re

from transcriptkit.core.enums import SourceMode
from transcriptkit.core.models import (
    EarningsCallDocument,
    Participant,
    QaPair,
    SourceMetadata,
    SpeakerBlock,
)


SECTION_NAMES = [
    "CORPORATE PARTICIPANTS",
    "OTHER PARTICIPANTS",
    "MANAGEMENT DISCUSSION SECTION",
    "QUESTION AND ANSWER SECTION",
    "Disclaimer",
]


def parse_earnings_call_text(text: str, *, filename: str | None = None) -> EarningsCallDocument:
    cleaned = _clean_text(text)
    metadata = _parse_metadata(cleaned, filename)
    corporate = _parse_participants(_section(cleaned, "CORPORATE PARTICIPANTS", "OTHER PARTICIPANTS"), True)
    other = _parse_participants(
        _section(cleaned, "OTHER PARTICIPANTS", "MANAGEMENT DISCUSSION SECTION"), False
    )
    management = _parse_management(
        _section(cleaned, "MANAGEMENT DISCUSSION SECTION", "QUESTION AND ANSWER SECTION"),
        corporate,
    )
    qa_pairs = _parse_qa(
        _section(cleaned, "QUESTION AND ANSWER SECTION", "Disclaimer"),
        corporate,
        other,
    )
    disclaimer = _section(cleaned, "Disclaimer", None).strip() or None

    return EarningsCallDocument(
        metadata=metadata,
        corporate_participants=corporate,
        other_participants=other,
        management_discussion=management,
        qa_pairs=qa_pairs,
        disclaimer=disclaimer,
        raw_text=cleaned,
    )


def _clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _parse_metadata(text: str, filename: str | None) -> SourceMetadata:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    date = next((line for line in lines if re.match(r"\d{1,2}-[A-Za-z]{3}-\d{4}", line)), None)
    company_line = next((line for line in lines if re.search(r"\([A-Z.]{1,8}\)", line)), "Unknown Company")
    company_match = re.match(r"(?P<company>.+?)\s+\((?P<ticker>[A-Z.]{1,8})\)", company_line)
    company = company_match.group("company") if company_match else company_line
    ticker = company_match.group("ticker") if company_match else None
    event_name = next((line for line in lines if "Earnings Call" in line), "Earnings Call")
    fiscal_match = re.search(r"(Q\d\s+\d{4})", event_name)
    fiscal_period = fiscal_match.group(1) if fiscal_match else None

    return SourceMetadata(
        mode=SourceMode.EARNINGS_CALL,
        source_type="pdf",
        platform="local",
        filename=filename,
        title=f"{company} {event_name}",
        company=company,
        ticker=ticker,
        event_name=event_name,
        fiscal_period=fiscal_period,
        date=date,
        language="en",
    )


def _section(text: str, start: str, end: str | None) -> str:
    start_index = text.find(start)
    if start_index == -1:
        return ""
    body_start = start_index + len(start)
    if end is None:
        return text[body_start:]
    end_index = text.find(end, body_start)
    if end_index == -1:
        return text[body_start:]
    return text[body_start:end_index]


def _parse_participants(section_text: str, corporate: bool) -> list[Participant]:
    lines = [line.strip() for line in section_text.splitlines() if line.strip()]
    participants: list[Participant] = []
    for index in range(0, len(lines), 2):
        name = lines[index]
        detail = lines[index + 1] if index + 1 < len(lines) else ""
        if corporate:
            title, company = _split_title_company(detail)
            participants.append(Participant(name=name, title=title, company=company))
        else:
            firm = detail.replace("Analyst, ", "").strip() if detail.startswith("Analyst, ") else detail
            participants.append(Participant(name=name, firm=firm, role="Analyst"))
    return participants


def _split_title_company(detail: str) -> tuple[str | None, str | None]:
    if "," not in detail:
        return detail or None, None
    title, company = detail.rsplit(",", 1)
    return title.strip(), company.strip()


def _parse_management(section_text: str, corporate: list[Participant]) -> list[SpeakerBlock]:
    speaker_names = ["Operator"] + [participant.name for participant in corporate]
    return _parse_speaker_blocks(section_text, speaker_names)


def _parse_speaker_blocks(section_text: str, speaker_names: list[str]) -> list[SpeakerBlock]:
    lines = [line.strip() for line in section_text.splitlines() if line.strip()]
    blocks: list[SpeakerBlock] = []
    current_speaker: str | None = None
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_speaker, current_lines
        if current_speaker and current_lines:
            blocks.append(SpeakerBlock(speaker=current_speaker, text=" ".join(current_lines).strip()))
        current_lines = []

    for line in lines:
        operator_match = re.match(r"Operator:\s*(?P<text>.+)", line)
        if operator_match:
            flush()
            current_speaker = "Operator"
            current_lines.append(operator_match.group("text"))
            continue
        if line in speaker_names:
            flush()
            current_speaker = line
            continue
        if current_speaker and not _looks_like_title(line):
            current_lines.append(line)

    flush()
    return blocks


def _parse_qa(
    section_text: str,
    corporate: list[Participant],
    other: list[Participant],
) -> list[QaPair]:
    corporate_names = [participant.name for participant in corporate]
    other_names = [participant.name for participant in other]
    blocks = _parse_speaker_blocks(section_text, ["Operator"] + other_names + corporate_names)
    qa_pairs: list[QaPair] = []
    current_questioner: str | None = None
    current_firm: str | None = None
    current_question: str | None = None

    other_by_name = {participant.name: participant for participant in other}
    for block in blocks:
        if block.speaker in other_by_name:
            current_questioner = block.speaker
            current_firm = other_by_name[block.speaker].firm
            current_question = block.text
        elif block.speaker in corporate_names and current_question:
            qa_pairs.append(
                QaPair(
                    analyst_name=current_questioner,
                    analyst_firm=current_firm,
                    question=current_question,
                    responder_names=[block.speaker],
                    answer=block.text,
                )
            )
            current_questioner = None
            current_firm = None
            current_question = None

    return qa_pairs


def _looks_like_title(line: str) -> bool:
    title_markers = ["Officer", "President", "Director", "Finance", "Analyst"]
    return any(marker in line for marker in title_markers)
```

- [ ] **Step 5: Run parser tests**

Run:

```powershell
pytest tests/unit/test_earnings_parser.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add src/transcriptkit/parsing/earnings_parser.py tests/unit/test_earnings_parser.py tests/fixtures/earnings_call_sample.txt
git commit -m "feat: parse earnings call transcript text"
```

## Task 5: PDF Text Extraction

**Files:**
- Create: `src/transcriptkit/parsing/pdf_parser.py`
- Test: `tests/unit/test_pdf_parser.py`

- [ ] **Step 1: Write PDF parser tests for missing file**

Create `tests/unit/test_pdf_parser.py`:

```python
from pathlib import Path

import pytest

from transcriptkit.core.errors import PdfExtractionError
from transcriptkit.parsing.pdf_parser import extract_pdf_text


def test_extract_pdf_text_rejects_missing_file():
    with pytest.raises(PdfExtractionError) as exc:
        extract_pdf_text(Path("missing.pdf"))

    assert "PDF file does not exist" in exc.value.message
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/unit/test_pdf_parser.py -q
```

Expected: FAIL because `extract_pdf_text` does not exist.

- [ ] **Step 3: Implement PDF extraction**

Create `src/transcriptkit/parsing/pdf_parser.py`:

```python
from pathlib import Path

from pypdf import PdfReader

from transcriptkit.core.errors import PdfExtractionError, RecoveryHint


def extract_pdf_text(path: Path) -> str:
    if not path.exists():
        raise PdfExtractionError(
            "PDF file does not exist.",
            technical_detail=str(path),
            recovery=RecoveryHint(
                message="Choose an existing transcript PDF.",
                action="provide_existing_pdf",
            ),
        )

    try:
        reader = PdfReader(str(path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception as exc:
        raise PdfExtractionError(
            "Unable to extract text from PDF.",
            technical_detail=str(exc),
            recovery=RecoveryHint(
                message="Provide a text transcript or another PDF.",
                action="provide_alternate_transcript",
            ),
        ) from exc

    stripped = text.strip()
    if not stripped:
        raise PdfExtractionError(
            "PDF text extraction returned empty text.",
            technical_detail=str(path),
            recovery=RecoveryHint(
                message="Use a text-based transcript PDF instead of a scanned PDF.",
                action="provide_text_based_pdf",
            ),
        )

    return stripped
```

- [ ] **Step 4: Run PDF parser tests**

Run:

```powershell
pytest tests/unit/test_pdf_parser.py -q
```

Expected: PASS.

- [ ] **Step 5: Commit**

```powershell
git add src/transcriptkit/parsing/pdf_parser.py tests/unit/test_pdf_parser.py
git commit -m "feat: extract text from transcript pdfs"
```

## Task 6: Earnings Call Markdown Renderer

**Files:**
- Create: `src/transcriptkit/rendering/templates/earnings_call.md.j2`
- Create: `src/transcriptkit/rendering/markdown.py`
- Test: `tests/unit/test_markdown_renderer.py`

- [ ] **Step 1: Write renderer tests**

Create `tests/unit/test_markdown_renderer.py`:

```python
from pathlib import Path

from transcriptkit.core.models import EarningsCallSummary, StructuredEarningsCallDocument
from transcriptkit.parsing.earnings_parser import parse_earnings_call_text
from transcriptkit.rendering.markdown import render_earnings_call_markdown


FIXTURE = Path("tests/fixtures/earnings_call_sample.txt")


def test_render_earnings_markdown_includes_required_sections():
    document = parse_earnings_call_text(FIXTURE.read_text(encoding="utf-8"), filename="sample.pdf")
    summary = EarningsCallSummary(
        one_sentence_conclusion="NVIDIA reported strong growth led by data center demand.",
        key_takeaways=["Revenue increased sharply year-over-year."],
        key_financial_numbers=["Total revenue was $82 billion."],
        guidance_or_outlook=["Management discussed future growth drivers."],
        management_statements=["Segmentation reflects current and future growth drivers."],
        analyst_concerns=["Analysts asked about segmentation."],
        risks=["Forward-looking statements remain uncertain."],
        notable_quotes=["The segmentation reflects our current and future growth drivers."],
    )

    rendered = render_earnings_call_markdown(
        StructuredEarningsCallDocument(document=document, summary=summary)
    )

    assert "# NVIDIA Corp. Q1 2027 Earnings Call" in rendered
    assert "## Content Summary" in rendered
    assert "## Corporate Participants" in rendered
    assert "## Question and Answer" in rendered
    assert "## Full Transcript" in rendered
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/unit/test_markdown_renderer.py -q
```

Expected: FAIL because renderer files do not exist.

- [ ] **Step 3: Create Markdown template**

Create `src/transcriptkit/rendering/templates/earnings_call.md.j2`:

```jinja
# {{ doc.metadata.title }}

## Cover

- Company: {{ doc.metadata.company or "" }}
- Ticker: {{ doc.metadata.ticker or "" }}
- Event: {{ doc.metadata.event_name or "" }}
- Fiscal Period: {{ doc.metadata.fiscal_period or "" }}
- Event Date: {{ doc.metadata.date or "" }}
- Source Type: {{ doc.metadata.source_type }}
- Original File: {{ doc.metadata.filename or "" }}

## Content Summary

### One-Sentence Conclusion

{{ summary.one_sentence_conclusion }}

### Key Takeaways
{% for item in summary.key_takeaways %}
- {{ item }}
{% endfor %}

### Key Financial Numbers
{% for item in summary.key_financial_numbers %}
- {{ item }}
{% endfor %}

### Guidance or Outlook
{% for item in summary.guidance_or_outlook %}
- {{ item }}
{% endfor %}

### Management's Most Important Statements
{% for item in summary.management_statements %}
- {{ item }}
{% endfor %}

### Main Analyst Concerns
{% for item in summary.analyst_concerns %}
- {{ item }}
{% endfor %}

### Risks and Uncertainties
{% for item in summary.risks %}
- {{ item }}
{% endfor %}

### Notable Quotes
{% for item in summary.notable_quotes %}
- {{ item }}
{% endfor %}

## Corporate Participants
{% for participant in doc.corporate_participants %}
- {{ participant.name }}{% if participant.title %}, {{ participant.title }}{% endif %}{% if participant.company %}, {{ participant.company }}{% endif %}
{% endfor %}

## Other Participants
{% for participant in doc.other_participants %}
- {{ participant.name }}{% if participant.firm %}, {{ participant.firm }}{% endif %}{% if participant.role %}, {{ participant.role }}{% endif %}
{% endfor %}

## Management Discussion
{% for block in doc.management_discussion %}
### {{ block.speaker }}

{{ block.text }}
{% endfor %}

## Question and Answer
{% for pair in doc.qa_pairs %}
### {{ pair.question_topic or "Question" }}

- Analyst: {{ pair.analyst_name or "" }}{% if pair.analyst_firm %}, {{ pair.analyst_firm }}{% endif %}
- Responders: {{ ", ".join(pair.responder_names) }}

**Question**

{{ pair.question }}

**Answer Summary**

{{ pair.answer_summary or "" }}

**Full Answer**

{{ pair.answer }}
{% endfor %}

{% if doc.closing_remarks %}
## Closing Remarks

{{ doc.closing_remarks }}
{% endif %}

## Full Transcript

{{ doc.raw_text }}

{% if doc.disclaimer %}
## Disclaimer

{{ doc.disclaimer }}
{% endif %}
```

- [ ] **Step 4: Implement renderer**

Create `src/transcriptkit/rendering/markdown.py`:

```python
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from transcriptkit.core.errors import RenderingError
from transcriptkit.core.models import StructuredEarningsCallDocument


TEMPLATE_DIR = Path(__file__).parent / "templates"


def render_earnings_call_markdown(structured: StructuredEarningsCallDocument) -> str:
    try:
        env = Environment(
            loader=FileSystemLoader(TEMPLATE_DIR),
            undefined=StrictUndefined,
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        template = env.get_template("earnings_call.md.j2")
        return template.render(doc=structured.document, summary=structured.summary).strip() + "\n"
    except Exception as exc:
        raise RenderingError(
            "Unable to render Earnings Call Markdown.",
            technical_detail=str(exc),
        ) from exc
```

- [ ] **Step 5: Run renderer tests**

Run:

```powershell
pytest tests/unit/test_markdown_renderer.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add src/transcriptkit/rendering tests/unit/test_markdown_renderer.py
git commit -m "feat: render earnings call markdown"
```

## Task 7: Phase 1 Pipeline

**Files:**
- Create: `src/transcriptkit/core/pipeline.py`
- Test: `tests/integration/test_earnings_pdf_pipeline.py`

- [ ] **Step 1: Write integration test with monkeypatched PDF extraction**

Create `tests/integration/test_earnings_pdf_pipeline.py`:

```python
from pathlib import Path

from transcriptkit.core.pipeline import run_earnings_pdf_pipeline


FIXTURE = Path("tests/fixtures/earnings_call_sample.txt")


def test_run_earnings_pdf_pipeline_writes_markdown(tmp_path, monkeypatch):
    sample_text = FIXTURE.read_text(encoding="utf-8")

    def fake_extract_pdf_text(path: Path) -> str:
        assert path.name == "sample.pdf"
        return sample_text

    monkeypatch.setattr("transcriptkit.core.pipeline.extract_pdf_text", fake_extract_pdf_text)

    output = run_earnings_pdf_pipeline(
        pdf_path=Path("sample.pdf"),
        output_dir=tmp_path,
    )

    assert output.exists()
    rendered = output.read_text(encoding="utf-8")
    assert "## Content Summary" in rendered
    assert "Total revenue was $82 billion." in rendered
    assert "## Full Transcript" in rendered
```

- [ ] **Step 2: Run integration test to verify failure**

Run:

```powershell
pytest tests/integration/test_earnings_pdf_pipeline.py -q
```

Expected: FAIL because `run_earnings_pdf_pipeline` does not exist.

- [ ] **Step 3: Implement deterministic phase 1 pipeline**

Create `src/transcriptkit/core/pipeline.py`:

```python
from pathlib import Path

from transcriptkit.core.enums import LanguageOption
from transcriptkit.core.models import EarningsCallDocument, EarningsCallSummary, StructuredEarningsCallDocument
from transcriptkit.parsing.earnings_parser import parse_earnings_call_text
from transcriptkit.parsing.pdf_parser import extract_pdf_text
from transcriptkit.rendering.filenames import build_output_filenames
from transcriptkit.rendering.markdown import render_earnings_call_markdown


def run_earnings_pdf_pipeline(
    *,
    pdf_path: Path,
    output_dir: Path,
    language_option: LanguageOption = LanguageOption.ORIGINAL_ONLY,
) -> Path:
    transcript_text = extract_pdf_text(pdf_path)
    document = parse_earnings_call_text(transcript_text, filename=pdf_path.name)
    summary = build_phase_1_summary(document)
    rendered = render_earnings_call_markdown(
        StructuredEarningsCallDocument(document=document, summary=summary)
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    filename = build_output_filenames(
        document.metadata.title,
        document.metadata.language,
        language_option,
    )[0]
    output_path = output_dir / filename
    output_path.write_text(rendered, encoding="utf-8")
    return output_path


def build_phase_1_summary(document: EarningsCallDocument) -> EarningsCallSummary:
    financial_numbers = _extract_financial_sentences(document.raw_text)
    analyst_concerns = [
        pair.question for pair in document.qa_pairs[:3] if pair.question
    ]
    notable_quotes = [
        block.text for block in document.management_discussion[:2] if block.text
    ]

    return EarningsCallSummary(
        one_sentence_conclusion=(
            f"{document.metadata.company or 'The company'} discussed "
            f"{document.metadata.event_name or 'its earnings call'} with management commentary "
            "and analyst Q&A."
        ),
        key_takeaways=financial_numbers[:3] or ["Management discussion and Q&A were extracted."],
        key_financial_numbers=financial_numbers[:5],
        guidance_or_outlook=["Phase 1 extracts guidance from available transcript sentences when present."],
        management_statements=notable_quotes[:3],
        analyst_concerns=analyst_concerns,
        risks=["Forward-looking statements and source disclaimers should be reviewed in the transcript."],
        notable_quotes=notable_quotes[:3],
    )


def _extract_financial_sentences(text: str) -> list[str]:
    sentences = [sentence.strip() for sentence in text.replace("\n", " ").split(".")]
    keywords = ["revenue", "income", "cash flow", "year-over-year", "sequentially", "$"]
    matches = [
        sentence + "."
        for sentence in sentences
        if any(keyword.lower() in sentence.lower() for keyword in keywords)
    ]
    return matches
```

- [ ] **Step 4: Run integration test**

Run:

```powershell
pytest tests/integration/test_earnings_pdf_pipeline.py -q
```

Expected: PASS.

- [ ] **Step 5: Run all tests**

Run:

```powershell
pytest -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add src/transcriptkit/core/pipeline.py tests/integration/test_earnings_pdf_pipeline.py
git commit -m "feat: add earnings pdf pipeline"
```

## Task 8: CLI Entry Point

**Files:**
- Create: `src/transcriptkit/app/cli.py`
- Test: `tests/integration/test_cli.py`

- [ ] **Step 1: Write CLI test**

Create `tests/integration/test_cli.py`:

```python
from pathlib import Path

from typer.testing import CliRunner

from transcriptkit.app.cli import app


def test_earnings_pdf_cli_writes_output(tmp_path, monkeypatch):
    runner = CliRunner()
    called = {}

    def fake_pipeline(pdf_path: Path, output_dir: Path):
        called["pdf_path"] = pdf_path
        called["output_dir"] = output_dir
        output = output_dir / "sample.en.md"
        output_dir.mkdir(parents=True, exist_ok=True)
        output.write_text("# Sample", encoding="utf-8")
        return output

    monkeypatch.setattr("transcriptkit.app.cli.run_earnings_pdf_pipeline", fake_pipeline)

    result = runner.invoke(
        app,
        ["earnings-pdf", "sample.pdf", "--output-dir", str(tmp_path)],
    )

    assert result.exit_code == 0
    assert "sample.en.md" in result.output
    assert called["pdf_path"] == Path("sample.pdf")
```

- [ ] **Step 2: Run CLI test to verify failure**

Run:

```powershell
pytest tests/integration/test_cli.py -q
```

Expected: FAIL because `transcriptkit.app.cli` does not exist.

- [ ] **Step 3: Implement CLI**

Create `src/transcriptkit/app/cli.py`:

```python
from pathlib import Path

import typer

from transcriptkit.core.pipeline import run_earnings_pdf_pipeline


app = typer.Typer(help="Convert media and transcripts into structured reports.")


@app.command("earnings-pdf")
def earnings_pdf(
    pdf_path: Path = typer.Argument(..., help="Path to an Earnings Call transcript PDF."),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory."),
) -> None:
    output_path = run_earnings_pdf_pipeline(pdf_path=pdf_path, output_dir=output_dir)
    typer.echo(f"Wrote {output_path}")
```

- [ ] **Step 4: Run CLI test**

Run:

```powershell
pytest tests/integration/test_cli.py -q
```

Expected: PASS.

- [ ] **Step 5: Run all tests**

Run:

```powershell
pytest -q
```

Expected: PASS.

- [ ] **Step 6: Commit**

```powershell
git add src/transcriptkit/app/cli.py tests/integration/test_cli.py
git commit -m "feat: add earnings pdf cli"
```

## Task 9: Manual Verification With the Provided NVDA PDF

**Files:**
- Modify: no source files unless verification finds a defect

- [ ] **Step 1: Run CLI against sample PDF**

Run:

```powershell
transcriptkit earnings-pdf "D:\xwechat_files\wxid_omaacn15d4l911_a01e\msg\file\2026-06\NVDA-Q1-2027-Earnings-Call-20-May-2026-5_00-PM-ET.pdf" --output-dir output
```

Expected: command prints a path ending in `.en.md`.

- [ ] **Step 2: Inspect generated Markdown headings**

Run:

```powershell
Select-String -Path "output\*.en.md" -Pattern "^# |^## " 
```

Expected headings include:

```text
# NVIDIA Corp. Q1 2027 Earnings Call
## Cover
## Content Summary
## Corporate Participants
## Other Participants
## Management Discussion
## Question and Answer
## Full Transcript
## Disclaimer
```

- [ ] **Step 3: Run all tests**

Run:

```powershell
pytest -q
```

Expected: PASS.

- [ ] **Step 4: Commit verification adjustments if source changed**

If source files changed to fix a defect:

```powershell
git add src tests
git commit -m "fix: handle nvda earnings pdf format"
```

If no source files changed, do not create an empty commit.

## Task 10: Documentation Update

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Add CLI usage to README**

Modify `README.md` so it contains:

```markdown
# TranscriptKit

TranscriptKit converts earnings call transcripts, podcasts, videos, and local media into structured transcript reports.

Phase 1 supports Earnings Call transcript PDFs and renders structured Markdown.

## Development

```powershell
python -m pip install -e ".[dev]"
pytest
```

## Usage

```powershell
transcriptkit earnings-pdf "path\to\transcript.pdf" --output-dir output
```

The command writes a Markdown report containing:

- Cover
- Content Summary
- Corporate Participants
- Other Participants
- Management Discussion
- Question and Answer
- Full Transcript
- Disclaimer, when present in the source
```

- [ ] **Step 2: Run tests after docs change**

Run:

```powershell
pytest -q
```

Expected: PASS.

- [ ] **Step 3: Commit**

```powershell
git add README.md
git commit -m "docs: add earnings pdf usage"
```

## Self-Review Checklist

- [ ] Product spec coverage: Phase 1 covers Earnings Call PDF input, content summary after cover, participants, management discussion, Q&A, full transcript, disclaimer, Markdown output, and filename rules.
- [ ] Architecture spec coverage: Phase 1 creates the package skeleton, core models, parser, renderer, pipeline, and CLI entry point described in the architecture spec.
- [ ] Explicitly out of scope: speech-to-text, Non-Earnings Call output, RSS, Apple Podcasts, Xiaoyuzhou, Spotify, YouTube, Bilibili, Chinese translation generation, PDF/DOCX export, and web UI.
- [ ] Completeness scan: this plan contains concrete file paths, concrete commands, and concrete code for each implementation step.
- [ ] Type consistency: model names used in tests match the implementation snippets.
