# TranscriptKit Phase 1 Media Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first working mainline workflow: local audio/video file to Non-Earnings Call Markdown.

**Architecture:** Start from a modular Python CLI package. The media pipeline validates a local file, normalizes it with ffmpeg, transcribes it through a swappable transcriber interface, creates a lightweight Non-Earnings Call document, and renders Markdown with full transcript included.

**Tech Stack:** Python 3.11+, pytest, pydantic, Jinja2, Typer, OpenAI Python SDK, ffmpeg/ffprobe subprocess wrappers.

---

## Scope

This plan implements the main audio/video path and intentionally excludes the deprecated PDF path.

In scope:

- Python package skeleton.
- Core models and errors for Non-Earnings Call documents.
- Local media input only.
- ffmpeg audio normalization to API-friendly mp3.
- ffprobe duration detection when available.
- OpenAI transcription backend using `gpt-4o-mini-transcribe` by default.
- Clear error if `OPENAI_API_KEY` is missing.
- Clear error if normalized audio exceeds the 25 MB transcription upload limit.
- Non-Earnings Call Markdown output with Cover, Summary & Notes, Chapters, and Full Transcript.
- CLI command: `transcriptkit media-file <path> --output-dir output`.

Out of scope:

- Earnings Call PDF parsing/rendering.
- YouTube/Bilibili downloading.
- RSS/Apple/Xiaoyuzhou/Spotify link resolution.
- Speaker diarization.
- LLM deep structuring/summarization beyond lightweight deterministic chaptering.
- Chinese translation output.
- PDF/DOCX export.

## Files

```text
pyproject.toml
README.md
src/transcriptkit/
  __init__.py
  app/cli.py
  core/enums.py
  core/errors.py
  core/models.py
  core/pipeline.py
  media/ffmpeg.py
  media/normalizer.py
  transcription/base.py
  transcription/openai_transcriber.py
  structuring/non_earnings.py
  rendering/filenames.py
  rendering/markdown.py
  rendering/templates/non_earnings.md.j2
tests/
  unit/
  integration/
```

## Tasks

### Task 1: Skeleton and Core Contracts

- [ ] Create package skeleton, dependencies, and CLI stub.
- [ ] Define enums: `SourceMode.NON_EARNINGS`, `InputType.FILE`, `LanguageOption.ORIGINAL_ONLY`.
- [ ] Define errors: `TranscriptKitError`, `MediaProcessingError`, `TranscriptionError`, `RenderingError`.
- [ ] Define models: `MediaInput`, `MediaMetadata`, `Transcript`, `Chapter`, `NonEarningsDocument`, `RenderedOutput`.
- [ ] Add tests for model defaults and error fields.
- [ ] Run `pytest -q`.
- [ ] Commit `chore: scaffold media pipeline package`.

### Task 2: Filename Rules

- [ ] Implement Unicode-safe `slugify_title`.
- [ ] Implement `build_output_filename(title, language="en") -> str`.
- [ ] Preserve Chinese characters, guard Windows reserved basenames, limit slug length.
- [ ] Add tests for ASCII title, Chinese title, reserved name, blank title.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: add media output filename rules`.

### Task 3: ffmpeg and ffprobe Wrappers

- [ ] Implement `probe_duration(path: Path) -> float | None` using `ffprobe`.
- [ ] Implement `normalize_audio(input_path: Path, output_dir: Path) -> Path` using `ffmpeg`.
- [ ] Normalize to mono mp3 suitable for transcription.
- [ ] Raise `MediaProcessingError` when input is missing, ffmpeg is missing, or subprocess exits nonzero.
- [ ] Add tests with monkeypatched subprocess calls.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: normalize local media audio`.

### Task 4: OpenAI Transcriber

- [ ] Define `Transcriber` protocol/base class.
- [ ] Implement `OpenAITranscriber(model="gpt-4o-mini-transcribe")`.
- [ ] Read API key from environment through the OpenAI SDK default behavior.
- [ ] Raise `TranscriptionError` with a clear message if `OPENAI_API_KEY` is missing.
- [ ] Reject files over 25 MB before upload.
- [ ] Call `client.audio.transcriptions.create(model=model, file=audio_file, response_format="text")`.
- [ ] Add tests with fake client and temporary audio file.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: add openai media transcription`.

### Task 5: Non-Earnings Structuring

- [ ] Implement deterministic `build_non_earnings_document`.
- [ ] Cover includes title, source platform `local_file`, original filename, duration, language, content type.
- [ ] Summary & Notes includes one-sentence summary from the first transcript paragraph, key takeaways as lightweight transcript-derived bullets, and empty lists for fields not known yet.
- [ ] Chapters default to 3-6 transcript chunks with approximate timestamp ranges when duration is known.
- [ ] Full Transcript is grouped under the same chapters.
- [ ] Add tests for chapter count, timestamp formatting, and full transcript inclusion.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: structure non earnings transcripts`.

### Task 6: Markdown Renderer

- [ ] Create `non_earnings.md.j2`.
- [ ] Implement `render_non_earnings_markdown`.
- [ ] Ensure sections are ordered: Cover, Summary & Notes, Chapters, Full Transcript.
- [ ] Add tests for headings, spacing, full transcript, and one trailing newline.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: render non earnings markdown`.

### Task 7: Media Pipeline

- [ ] Implement `run_media_file_pipeline(input_path, output_dir, transcriber=None) -> Path`.
- [ ] Validate local media file.
- [ ] Probe duration.
- [ ] Normalize audio.
- [ ] Transcribe audio.
- [ ] Structure Non-Earnings document.
- [ ] Render Markdown and write UTF-8 output.
- [ ] Add integration test using fake normalizer/transcriber or monkeypatches.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: add local media pipeline`.

### Task 8: CLI

- [ ] Add `transcriptkit media-file <path> --output-dir output`.
- [ ] Print `Wrote <path>` on success.
- [ ] Catch `TranscriptKitError`, print clean error and recovery hint, exit 1.
- [ ] Add CLI success and failure tests.
- [ ] Run `pytest -q`.
- [ ] Commit `feat: add media file cli`.

### Task 9: Manual Verification

- [ ] Verify `ffmpeg -version` and `ffprobe -version`.
- [ ] If an audio/video sample is available, run the CLI with `OPENAI_API_KEY`.
- [ ] If no API key is available, verify pipeline with a fake transcriber integration test and document that live transcription was not run.
- [ ] Run `pytest -q` and `ruff check .`.
- [ ] Commit verification fixes if needed.

### Task 10: README

- [ ] Document Python 3.11+, ffmpeg requirement, `OPENAI_API_KEY`, install command, and `media-file` usage.
- [ ] State Phase 1 supports local audio/video files only.
- [ ] Run `pytest -q`.
- [ ] Commit `docs: add media pipeline usage`.

