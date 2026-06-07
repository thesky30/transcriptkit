# TranscriptKit Product Design

> Historical note: this document is an early product draft. The current implementation contract
> is documented in `docs/current-architecture.md`. The active product path focuses on audio,
> video, podcast inputs, Volcengine ASR, DeepSeek structuring, and Markdown output.

Date: 2026-06-07
Status: Draft for user review

## 1. Overview

TranscriptKit is a personal productivity tool that converts audio, video, podcast, and earnings call inputs into structured transcript documents. The product has two distinct modes:

- Earnings Call mode, optimized for financial call transcripts, investor relations audio, and earnings call PDFs.
- Non-Earnings Call mode, optimized for podcasts, videos, interviews, courses, talks, and uploaded media files.

The core design principle is to preserve the original transcript while adding a concise, useful structure above it. The output should feel like a polished transcript report rather than a raw speech-to-text dump.

## 2. Goals

- Support common personal inputs: podcast links, Bilibili videos, YouTube videos, podcast files, local audio/video files, and earnings call materials.
- Prefer high-quality existing transcripts when available, especially for earnings calls.
- Produce structured Markdown outputs with complete full transcripts included by default.
- Keep the first product version simple: one Earnings Call workflow and one unified Non-Earnings Call workflow.
- Support English and Chinese output rules without mixing multiple language versions in one file.

## 3. Non-Goals

- No multi-user accounts, team workspace, permissions, or cloud collaboration in the first version.
- No complex output template picker for Non-Earnings Call mode.
- No personal action/task section in Non-Earnings Call output.
- No requirement to support paid or private platform content unless the user provides an accessible file or link.
- No guarantee that Spotify podcast links can always resolve to downloadable audio.

## 4. Product Modes

### 4.1 Input Mode Selection

The input screen should ask the user to choose:

- Earnings Call
- Non-Earnings Call

The backend may still attempt automatic detection. If the system detects earnings call markers such as "Corporate Participants", "Question and Answer Section", "Corrected Transcript", a ticker, or a fiscal quarter, it can suggest switching to Earnings Call mode.

### 4.2 Earnings Call Mode

Earnings Call mode is for:

- Transcript PDFs, such as FactSet CallStreet PDFs.
- Transcript web pages from company investor relations sites or third-party providers.
- Investor relations webcast/audio replay links.
- Earnings call video links.
- Uploaded earnings call audio, video, or transcript files.

Processing priority:

1. If the input is a transcript PDF, parse the PDF text directly.
2. If the input is a transcript web page, extract the transcript HTML/text directly.
3. If the input is an earnings call audio, video, or webcast, download or extract audio and run speech-to-text.
4. If transcript extraction fails, ask the user for an alternate transcript file, accessible URL, or media file.

### 4.3 Non-Earnings Call Mode

Non-Earnings Call mode is for:

- Podcast links.
- Xiaoyuzhou links.
- Apple Podcasts links.
- Spotify podcast links.
- Podcast RSS feeds.
- YouTube videos.
- Bilibili videos.
- Uploaded audio/video/podcast files.

Processing priority:

1. Direct RSS feed: parse RSS and locate episode enclosure audio.
2. Apple Podcasts link: extract iTunes ID, resolve to RSS through PodcastIndex or Apple lookup, then parse RSS.
3. Xiaoyuzhou link: extract Xiaoyuzhou ID and resolve through RSSHub route `/xiaoyuzhou/podcast/:id`, then parse RSS.
4. Spotify podcast link: resolve metadata, search for matching public RSS through PodcastIndex or Apple, then parse RSS. If no matching RSS is found, ask the user to provide an RSS/Apple link or upload a file.
5. YouTube or Bilibili link: use yt-dlp to extract audio.
6. Uploaded media file: process directly.

## 5. Output Language Rules

The default output language follows the source language:

- English input produces an English output by default.
- Chinese input produces a Chinese output by default.

For English inputs, the user can choose:

- Original-language output only.
- Original-language output plus a separate full Chinese version.
- Chinese version only.

Chinese versions must be written as separate files, not appended to the English file.

Suggested file naming:

- English source, default: `title.en.md`
- English source plus Chinese version: `title.en.md` and `title.zh.md`
- English source, Chinese only: `title.zh.md`
- Chinese source, default: `title.zh.md`

## 6. Earnings Call Output Design

Earnings Call output should mirror professional transcript reports while adding a summary page immediately after the cover.

### 6.1 File Structure

1. Cover
2. Content Summary
3. Corporate Participants
4. Other Participants
5. Management Discussion
6. Question and Answer
7. Closing Remarks
8. Full Transcript
9. Disclaimer, if present in the source

### 6.2 Cover

The cover should include:

- Company name
- Ticker
- Event name
- Fiscal period
- Event date
- Source type
- Transcript provider, if known
- Original source link or filename

### 6.3 Content Summary

The content summary page should fit the role of a one-page overview. It should include:

- One-sentence conclusion
- Three to seven key takeaways
- Key financial numbers
- Guidance or outlook
- Management's most important statements
- Main analyst concerns
- Risks and uncertainties
- Notable quotes

### 6.4 Participants

Corporate participants should include:

- Name
- Title
- Company

Other participants should include:

- Name
- Firm
- Role, usually analyst

### 6.5 Management Discussion

Prepared remarks should be grouped by speaker. Each speaker block should include:

- Speaker name
- Speaker title, if known
- Cleaned transcript text

### 6.6 Question and Answer

Q&A should be structured by question. Each Q&A block should include:

- Analyst name
- Analyst firm
- Question topic
- Original question
- Responding speaker or speakers
- Answer summary
- Full answer

### 6.7 Full Transcript

The full transcript should be included in the output file by default. For transcript PDFs and web pages, preserve the source transcript content after cleanup. For audio-derived transcripts, include the full speech-to-text result.

## 7. Non-Earnings Call Output Design

Non-Earnings Call output uses one unified template. It is report-first, with the full transcript attached after the structured sections.

### 7.1 File Structure

1. Cover
2. Summary & Notes
3. Chapters
4. Full Transcript

### 7.2 Cover

The cover should include:

- Title
- Source platform
- Original link
- Creator, channel, or podcast
- Publish date, if available
- Duration, if available
- Language
- Content type

The cover should not include processing time.

### 7.3 Summary & Notes

Summary and structured notes should be combined into a single section. It should include:

- One-sentence summary
- Core theme
- Key takeaways
- Important arguments and evidence
- Examples, stories, or cases
- Key terms, people, companies, books, and products
- Notable quotes
- Open questions or unresolved points

### 7.4 Chapters

Chapters should be semantic rather than mechanical. The system should avoid splitting purely by fixed time intervals unless no better segmentation is possible.

Each chapter should include:

- Timestamp range
- Chapter title
- Chapter summary
- Key points

### 7.5 Full Transcript

The full transcript should be included by default in the same output file.

The transcript should be organized by chapter:

- Chapter title
- Timestamp range
- Full transcript text for that chapter

Timestamp granularity should be chapter-level only. Sentence-level or short-paragraph timestamps are not required by default because the expected reading workflow does not prioritize frequent return to the original media.

Speaker labels should be included if available or confidently inferred. If speaker labeling is unreliable, the system should omit labels rather than inventing them.

## 8. Input Acquisition Concepts

### 8.1 Podcast Links

Podcast processing should prefer RSS because RSS is the standard underlying format for open podcasts. A podcast RSS feed contains episode metadata and usually includes an `enclosure` tag for each episode. The enclosure URL is the direct media file URL used for download.

### 8.2 Apple Podcasts

Apple Podcasts links usually contain an iTunes ID. The system should extract that ID and resolve the original RSS feed through PodcastIndex or Apple lookup. Once the RSS feed is found, normal RSS parsing applies.

### 8.3 Xiaoyuzhou

Xiaoyuzhou can be handled through RSSHub's `/xiaoyuzhou/podcast/:id` route. The app should allow configuration of an RSSHub base URL so users are not forced to rely on a public RSSHub instance.

### 8.4 Spotify Podcasts

Spotify is treated as a metadata source, not a reliable full-audio source. The system should use Spotify metadata to search for a matching public RSS feed. If no feed is found, the user should be asked for another source or a local file.

### 8.5 YouTube and Bilibili

YouTube and Bilibili should be handled through yt-dlp for audio extraction. ffmpeg should normalize the extracted audio before transcription.

### 8.6 Local Files

Uploaded audio or video files should bypass link resolution and go directly to audio normalization and transcription.

## 9. Architecture

The system should use a pipeline architecture with narrow, testable stages.

### 9.1 Components

- Input classifier: identifies mode, source type, and platform.
- Source resolver: converts platform links into transcript text, RSS feed, media URL, or downloadable media.
- Media fetcher: downloads audio/video or podcast media.
- Audio normalizer: uses ffmpeg to create a consistent audio format for transcription.
- Transcription service: converts audio into text with optional timestamps and speaker hints.
- Transcript parser: parses PDF, HTML, or speech-to-text into a normalized transcript model.
- Structuring service: generates summaries, sections, chapters, Q&A, and notes.
- Renderer: writes Markdown files and later can support PDF or DOCX exports.

### 9.2 Normalized Data Model

The internal model should separate source metadata from transcript content.

Source metadata:

- mode
- source type
- platform
- original URL or filename
- title
- creator or company
- date
- duration
- language

Transcript content:

- sections
- speakers
- speaker turns
- chapters
- Q&A pairs, for earnings calls
- full transcript text

Rendered outputs should be generated from this normalized model.

## 10. Error Handling

The system should produce clear recoverable errors:

- RSS feed not found: ask for RSS, Apple link, or uploaded file.
- Spotify match not found: explain that Spotify does not reliably expose full podcast audio and ask for another source.
- yt-dlp download failure: show platform-specific failure and suggest upload or alternate link.
- PDF text extraction failure: ask for another transcript PDF, text file, or source link.
- Speech-to-text failure: keep the downloaded/normalized audio if available and let the user retry.
- Unknown language: default to source language if detected later; otherwise ask the user.

The system should avoid silent fallbacks that produce low-quality or misleading output.

## 11. Testing Strategy

### 11.1 Unit Tests

- URL classification for Apple Podcasts, Xiaoyuzhou, Spotify, YouTube, Bilibili, direct RSS, and local files.
- iTunes ID extraction from Apple Podcasts URLs.
- Xiaoyuzhou ID extraction from Xiaoyuzhou URLs.
- RSS enclosure extraction.
- Output filename generation for English and Chinese variants.
- Markdown rendering for Earnings Call and Non-Earnings Call models.

### 11.2 Integration Tests

- PDF transcript input to Earnings Call Markdown output.
- RSS feed input to media URL extraction.
- YouTube/Bilibili URL to normalized audio, using mocked yt-dlp when needed.
- English source with Chinese-only output option.
- English source with separate English and Chinese output files.

### 11.3 Golden File Tests

Maintain a small set of expected Markdown outputs for:

- Earnings Call transcript PDF.
- English podcast transcript.
- Chinese podcast transcript.
- Video transcript.

Golden files should verify section order, required headings, metadata presence, and full transcript inclusion.

## 12. MVP Scope

The first implementation should prioritize:

- Earnings Call mode with transcript PDF input.
- Non-Earnings Call mode with local audio/video input.
- Non-Earnings Call mode with YouTube and Bilibili links through yt-dlp.
- Podcast RSS and Apple Podcasts resolution.
- Markdown rendering with full transcript included.
- Separate Chinese output file when requested.

Xiaoyuzhou via RSSHub and Spotify RSS matching are important but can be implemented after the core pipeline is stable if needed.

## 13. Open Product Decisions

- Which speech-to-text engine to use locally or through an API.
- Whether to export only Markdown in the first version or include PDF/DOCX export.
- Whether the first UI should be a CLI, local web app, or simple desktop-friendly web interface.
- Whether earnings call transcript webpages should be supported in the first release or after PDF support.
