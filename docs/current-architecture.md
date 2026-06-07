# Current Architecture

Status: Current as of the `65519fa` implementation line.

## Overview

TranscriptKit is a modular Python CLI. It converts media inputs into structured Markdown transcript reports.

The current default provider stack is:

```text
ASR: Volcengine Seed ASR 2.0
Structuring: DeepSeek
Temporary storage: Volcengine TOS
Media normalization: ffmpeg / ffprobe
Media URL download: yt-dlp
```

OpenAI transcription and translation code still exists as a legacy or injectable backend, but it is not the default product path.

## Input Flows

### `media-file`

```text
local audio/video file
-> validate file
-> ffprobe duration
-> ffmpeg normalize to mp3
-> upload normalized audio to TOS
-> generate temporary signed URL
-> Volcengine Seed ASR 2.0 transcribe_url
-> DeepSeek structure transcript
-> Markdown output
-> best-effort TOS temporary object cleanup
```

### `media-url`

```text
YouTube / Bilibili / compatible media URL
-> yt-dlp download
-> ffprobe duration
-> ffmpeg normalize to mp3
-> upload normalized audio to TOS
-> generate temporary signed URL
-> Volcengine Seed ASR 2.0 transcribe_url
-> DeepSeek structure transcript
-> Markdown output
-> best-effort TOS temporary object cleanup
```

### `podcast-url`

```text
RSS / Apple Podcasts / podcast page
-> resolve RSS feed
-> find first audio enclosure
-> pass enclosure URL directly to Volcengine Seed ASR 2.0
-> DeepSeek structure transcript
-> Markdown output
```

Podcast RSS often already provides a public audio URL, so it usually skips local download and TOS upload.

## Module Boundaries

```text
src/transcriptkit/
  app/
    cli.py                      CLI commands and error display
  core/
    enums.py                    source/language choices
    errors.py                   typed domain errors and recovery hints
    models.py                   pydantic data models
    outputs.py                  writes one or more Markdown outputs
    pipeline.py                 end-to-end orchestration
  media/
    ffmpeg.py                   ffprobe and ffmpeg subprocess wrappers
    normalizer.py               local audio normalization
  rendering/
    filenames.py                cross-platform safe filenames
    markdown.py                 Jinja rendering
    templates/                  Markdown templates
  sources/
    podcast_links.py            Apple/HTML podcast page to RSS
    podcast_rss.py              RSS enclosure resolution and optional download
    url_downloader.py           yt-dlp wrapper
  storage/
    base.py                     storage uploader protocol and UploadedAudio
    tos_uploader.py             TOS upload and signed URL generation
  structuring/
    deepseek_structurer.py      DeepSeek JSON structuring
    non_earnings.py             deterministic fallback structuring
  transcription/
    base.py                     file transcriber protocol
    openai_transcriber.py       legacy/injectable backend
    volcengine_asr.py           Seed ASR 2.0 URL transcriber
  translation/
    openai_translator.py        optional legacy Chinese Markdown translation
```

## Environment Variables

Default cloud path:

```text
VOLCENGINE_ASR_API_KEY
DEEPSEEK_API_KEY
TOS_ACCESS_KEY
TOS_SECRET_KEY
TOS_ENDPOINT
TOS_REGION
TOS_BUCKET
```

Optional:

```text
TOS_PREFIX=transcriptkit/tmp
TOS_SIGNED_URL_EXPIRES_SECONDS=7200
VOLCENGINE_ASR_APP_KEY
VOLCENGINE_ASR_ACCESS_KEY
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

## Output Model

Pipelines return `RenderedOutput`:

```text
primary_file
secondary_files
language
format
```

`--language-output both` writes separate files, such as:

```text
title.en.md
title.zh.md
```

## Provider Notes

- Volcengine Seed ASR expects an audio URL it can download.
- Local files and downloaded videos must be uploaded to object storage first.
- TOS signed URLs are temporary bearer URLs. Anyone with the URL can access the object until expiry.
- Cleanup is best-effort; do not rely on it as the only lifecycle control. Configure TOS lifecycle rules for the temporary prefix.

## Known Gaps

- No real cloud integration test is committed because tests must not require paid credentials.
- No Alibaba ASR backend yet.
- No automatic sample benchmark harness yet.
- Spotify podcast pages are rejected unless the user provides a publisher RSS feed.
- Local OpenAI/fallback code exists but should not be the default product path.
