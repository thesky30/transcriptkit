# TranscriptKit Code Architecture Design

> Historical note: this document is an early architecture draft. The current implementation
> contract is documented in `docs/current-architecture.md`. In particular, the PDF/earnings-call
> path described below is not the active product path.

Date: 2026-06-07
Status: Draft for user review
Related spec: `docs/superpowers/specs/2026-06-07-transcriptkit-design.md`

## 1. Architecture Choice

TranscriptKit should start as a modular Python monolith.

This keeps the first version simple while still giving the project clean module boundaries. The core package should contain the pipeline, source adapters, transcription interfaces, parsing logic, structuring logic, and renderers. CLI or future web UI layers should stay thin and call the same core pipeline.

Rejected alternatives:

- Task queue backend: useful later for long-running multi-user jobs, but too heavy for the first personal productivity version.
- Loose script collection: fastest for experiments, but likely to become difficult to test and extend.

The recommended design is:

- Modular monolith now.
- Adapter-style source resolvers.
- Interface-based transcription and structuring services.
- Renderer-based output generation.
- Future task queue can wrap the pipeline without rewriting the core.

## 2. Project Layout

```text
transcriptkit/
  pyproject.toml
  README.md
  docs/
  src/
    transcriptkit/
      __init__.py

      app/
        cli.py
        config.py

      core/
        models.py
        enums.py
        pipeline.py
        errors.py

      inputs/
        classifier.py
        validators.py

      sources/
        base.py
        rss.py
        apple_podcasts.py
        xiaoyuzhou.py
        spotify.py
        youtube.py
        bilibili.py
        local_file.py
        earnings_pdf.py
        earnings_html.py

      media/
        downloader.py
        audio_normalizer.py
        ffmpeg.py

      transcription/
        base.py
        openai_transcriber.py
        local_whisper.py

      parsing/
        pdf_parser.py
        html_parser.py
        raw_transcript_parser.py
        earnings_parser.py

      structuring/
        base.py
        earnings_call.py
        non_earnings.py
        translation.py
        prompts/

      rendering/
        markdown.py
        filenames.py
        templates/
          earnings_call.md.j2
          non_earnings.md.j2

      storage/
        workspace.py
        artifacts.py

  tests/
    unit/
    integration/
    golden/
```

## 3. Pipeline

All workflows should pass through the same high-level pipeline.

```text
SourceInput
  -> InputClassifier
  -> SourceResolver
  -> ResolvedSource
  -> MediaFetcher / AudioNormalizer, if media is needed
  -> TranscriptionService, if transcript text is not already available
  -> TranscriptParser
  -> StructuringService
  -> Renderer
  -> RenderedOutput
```

The pipeline should not know platform-specific details. It should delegate those details to source resolvers.

## 4. Core Data Models

### 4.1 SourceInput

Represents what the user submitted.

Fields:

- `mode`: `earnings_call` or `non_earnings`
- `input_type`: `url` or `file`
- `raw_value`: URL or local file path
- `language_option`: `original_only`, `original_plus_zh`, or `zh_only`

### 4.2 SourceMetadata

Represents normalized source metadata.

Fields:

- `mode`
- `source_type`
- `platform`
- `original_url`
- `filename`
- `title`
- `creator`
- `company`
- `ticker`
- `event_name`
- `fiscal_period`
- `date`
- `duration`
- `language`

### 4.3 ResolvedSource

Represents the result of resolving the input.

Fields:

- `metadata`
- `source_kind`: `pdf_transcript`, `html_transcript`, `rss_audio`, `youtube_video`, `bilibili_video`, `local_media`, or `local_transcript`
- `transcript_text`
- `media_url`
- `media_file`
- `auxiliary_files`

At least one of `transcript_text`, `media_url`, or `media_file` must be present.

### 4.4 TranscriptDocument

Represents a parsed transcript before high-level structuring.

Fields:

- `metadata`
- `speakers`
- `sections`
- `speaker_turns`
- `chapters`
- `qa_pairs`
- `raw_text`

### 4.5 StructuredDocument

Represents the final semantic document before rendering.

Common fields:

- `metadata`
- `cover`
- `summary`
- `chapters`
- `full_transcript`

Earnings Call fields:

- `corporate_participants`
- `other_participants`
- `management_discussion`
- `qa_pairs`
- `closing_remarks`
- `disclaimer`

Non-Earnings Call fields:

- `summary_notes`
- `chapter_summaries`

### 4.6 RenderedOutput

Represents generated output files.

Fields:

- `primary_file`
- `secondary_files`
- `language`
- `format`
- `metadata`

## 5. Module Responsibilities

### 5.1 `app`

Contains user-facing entry points.

- `cli.py`: command-line entry point.
- `config.py`: loads user configuration such as output directory, RSSHub base URL, API keys, and transcription backend.

This layer should not contain platform parsing, speech-to-text, or rendering logic.

### 5.2 `core`

Contains shared models, enums, errors, and the orchestration pipeline.

- `models.py`: typed data models.
- `enums.py`: source modes, source types, language options, platform identifiers.
- `pipeline.py`: coordinates the end-to-end workflow.
- `errors.py`: recoverable domain errors.

### 5.3 `inputs`

Classifies and validates user input.

Responsibilities:

- Detect URL vs file.
- Detect likely platform.
- Validate local file existence.
- Detect obvious Earnings Call markers when possible.
- Return classification only, not resolved content.

### 5.4 `sources`

Contains one resolver per source family.

Each resolver accepts a `SourceInput` or classified input and returns a `ResolvedSource`.

Resolvers:

- `rss.py`: direct RSS feed parsing and enclosure extraction.
- `apple_podcasts.py`: iTunes ID extraction and RSS lookup.
- `xiaoyuzhou.py`: Xiaoyuzhou ID extraction and RSSHub feed URL construction.
- `spotify.py`: metadata lookup and public RSS matching.
- `youtube.py`: YouTube URL handling through yt-dlp.
- `bilibili.py`: Bilibili URL handling through yt-dlp.
- `local_file.py`: local audio, video, or transcript file handling.
- `earnings_pdf.py`: transcript PDF text extraction.
- `earnings_html.py`: transcript web page extraction.

### 5.5 `media`

Handles media download and audio preparation.

Responsibilities:

- Download media URLs.
- Wrap yt-dlp usage.
- Wrap ffmpeg usage.
- Normalize audio for transcription.

This module should produce stable local media paths and avoid leaking subprocess details into the pipeline.

### 5.6 `transcription`

Converts normalized audio into transcript text.

The module should define a `Transcriber` interface so the backend can be swapped.

Possible implementations:

- `openai_transcriber.py`
- `local_whisper.py`

The first implementation can support only one backend, but the interface should be stable from the start.

### 5.7 `parsing`

Transforms raw text into `TranscriptDocument`.

Responsibilities:

- Parse PDF-extracted text.
- Parse HTML-extracted transcript text.
- Parse raw speech-to-text output.
- Identify Earnings Call sections such as participants, management discussion, Q&A, closing remarks, and disclaimer.
- Keep parsing deterministic where possible. LLMs should be used in structuring, not for basic section boundary detection when rules are sufficient.

### 5.8 `structuring`

Transforms `TranscriptDocument` into `StructuredDocument`.

Responsibilities:

- Generate Earnings Call content summary.
- Generate Earnings Call Q&A summaries and topics.
- Generate Non-Earnings Call summary and notes.
- Generate semantic chapters.
- Generate Chinese versions when requested.

This module may call an LLM. Prompt templates should live under `structuring/prompts/`.

### 5.9 `rendering`

Writes structured documents to files.

Responsibilities:

- Generate Markdown.
- Apply the Earnings Call template.
- Apply the Non-Earnings Call template.
- Generate filenames such as `title.en.md` and `title.zh.md`.
- Ensure Chinese output is written as a separate file.

### 5.10 `storage`

Manages local working files and generated artifacts.

Responsibilities:

- Create per-run workspace directories.
- Store downloaded media.
- Store normalized audio.
- Store generated outputs.
- Clean temporary files when safe.

## 6. Earnings Call Flow

```text
PDF input
  -> InputClassifier
  -> EarningsPdfResolver
  -> transcript_text
  -> EarningsParser
  -> TranscriptDocument
  -> EarningsCallStructurer
  -> StructuredDocument
  -> MarkdownRenderer
  -> output Markdown
```

The first version should prioritize this PDF path because it can produce high-quality output without solving speech-to-text first.

## 7. Non-Earnings Call Flow

```text
URL or file input
  -> InputClassifier
  -> SourceResolver
  -> media_file or transcript_text
  -> AudioNormalizer, if needed
  -> Transcriber, if needed
  -> RawTranscriptParser
  -> NonEarningsStructurer
  -> StructuredDocument
  -> MarkdownRenderer
  -> output Markdown
```

For Non-Earnings Call mode, the final transcript should be grouped by semantic chapter, with chapter-level timestamps only.

## 8. Language Output Flow

For English inputs:

```text
original_only
  -> render title.en.md

original_plus_zh
  -> render title.en.md
  -> translate/structure Chinese version
  -> render title.zh.md

zh_only
  -> translate/structure Chinese version
  -> render title.zh.md
```

For Chinese inputs:

```text
default
  -> render title.zh.md
```

Chinese output should never be appended to the English file.

## 9. Error Handling Design

Use typed domain errors so CLI or future UI layers can present helpful messages.

Suggested errors:

- `UnsupportedInputError`
- `SourceResolutionError`
- `RssFeedNotFoundError`
- `SpotifyMatchNotFoundError`
- `MediaDownloadError`
- `AudioNormalizationError`
- `TranscriptionError`
- `PdfExtractionError`
- `StructuringError`
- `RenderingError`

Errors should include:

- user-facing message
- technical detail
- source platform, if known
- recommended recovery action

## 10. Testing Strategy

### 10.1 Unit Tests

- Input classification.
- Apple iTunes ID extraction.
- Xiaoyuzhou ID extraction.
- RSS enclosure extraction.
- Filename generation.
- Renderer output section ordering.
- Earnings Call PDF section detection.

### 10.2 Integration Tests

- Earnings Call PDF to Markdown.
- Local media file to Non-Earnings Call Markdown, using a mocked transcriber.
- YouTube/Bilibili resolver to media fetch, using mocked subprocess calls.
- RSS feed to media URL.
- English source with separate Chinese output files.

### 10.3 Golden Tests

Use expected Markdown snapshots for:

- Earnings Call transcript PDF.
- English Non-Earnings Call output.
- Chinese Non-Earnings Call output.
- English input with separate Chinese output.

Golden tests should verify:

- Required sections exist.
- Section order is correct.
- Full transcript is included.
- Chinese and English outputs are separate files.

## 11. First Implementation Order

1. Create package skeleton and core models.
2. Implement Markdown renderer and filename rules.
3. Implement Earnings Call PDF parser path.
4. Implement Earnings Call Markdown output.
5. Implement local media input with mocked transcription.
6. Add real transcription backend.
7. Implement Non-Earnings Call structuring and rendering.
8. Add YouTube and Bilibili resolvers through yt-dlp.
9. Add RSS and Apple Podcasts resolvers.
10. Add Xiaoyuzhou RSSHub resolver.
11. Add Spotify metadata-to-RSS matching.

This order gives an early working path for the sample Earnings Call PDF while keeping the broader media pipeline extensible.

## 12. Open Engineering Decisions

- Whether models should use Pydantic or standard dataclasses.
- Which transcription backend to implement first.
- Which LLM provider and prompt format to use for structuring.
- Whether the first user interface should be CLI-only or include a local web app.
- Whether to keep downloaded media by default or clean it after output generation.
