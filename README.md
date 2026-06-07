# TranscriptKit

TranscriptKit converts podcasts, videos, and local audio/video files into structured Markdown transcript reports.

Current default cloud pipeline:

```text
Input
-> audio acquisition / ffmpeg normalization
-> Volcengine TOS temporary upload when needed
-> Volcengine Seed ASR 2.0 transcription
-> DeepSeek structured notes
-> Markdown output
```

## Supported Inputs

- `media-file`: local audio or video files.
- `media-url`: public video/audio pages supported by `yt-dlp`, such as YouTube and Bilibili when accessible.
- `podcast-url`: podcast RSS feed URLs, Apple Podcasts show URLs, and podcast pages that expose RSS links.

Podcast RSS inputs can usually go directly to ASR because RSS `enclosure` URLs are public audio URLs. Local files and downloaded videos are normalized locally, uploaded to TOS, and submitted to ASR through a temporary signed URL.

## Requirements

- Python 3.11+
- ffmpeg and ffprobe on PATH
- Cloud credentials for the default pipeline:
  - `VOLCENGINE_ASR_API_KEY`
  - `DEEPSEEK_API_KEY`
  - `TOS_ACCESS_KEY`
  - `TOS_SECRET_KEY`
  - `TOS_ENDPOINT`
  - `TOS_REGION`
  - `TOS_BUCKET`

Optional:

- `TOS_PREFIX`, defaults to `transcriptkit/tmp`
- `TOS_SIGNED_URL_EXPIRES_SECONDS`, defaults to `7200`
- Legacy Volcengine ASR auth: `VOLCENGINE_ASR_APP_KEY` plus `VOLCENGINE_ASR_ACCESS_KEY`

## Install

Windows PowerShell:

```powershell
python -m pip install -e ".[dev]"
ffmpeg -version
ffprobe -version
```

macOS:

```bash
brew install ffmpeg
python3.11 -m pip install -e ".[dev]"
ffmpeg -version
ffprobe -version
```

Linux:

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg
python3.11 -m pip install -e ".[dev]"
```

## Usage

Windows PowerShell:

```powershell
$env:VOLCENGINE_ASR_API_KEY="..."
$env:DEEPSEEK_API_KEY="..."
$env:TOS_ACCESS_KEY="..."
$env:TOS_SECRET_KEY="..."
$env:TOS_ENDPOINT="tos-cn-beijing.volces.com"
$env:TOS_REGION="cn-beijing"
$env:TOS_BUCKET="your-bucket"

transcriptkit media-file "path\to\audio-or-video.mp4" --output-dir output
transcriptkit media-url "https://www.bilibili.com/video/..." --output-dir output
transcriptkit podcast-url "https://example.com/feed.xml" --output-dir output
transcriptkit podcast-url "https://podcasts.apple.com/us/podcast/example/id123456789" --output-dir output
```

macOS/Linux:

```bash
export VOLCENGINE_ASR_API_KEY="..."
export DEEPSEEK_API_KEY="..."
export TOS_ACCESS_KEY="..."
export TOS_SECRET_KEY="..."
export TOS_ENDPOINT="tos-cn-beijing.volces.com"
export TOS_REGION="cn-beijing"
export TOS_BUCKET="your-bucket"

transcriptkit media-file "/path/to/audio-or-video.mp4" --output-dir output
transcriptkit media-url "https://www.youtube.com/watch?v=..." --output-dir output
transcriptkit podcast-url "https://example.com/feed.xml" --output-dir output
```

Language output:

```bash
transcriptkit media-file sample.mp4 --output-dir output --language-output original
transcriptkit media-file sample.mp4 --output-dir output --language-output zh
transcriptkit media-file sample.mp4 --output-dir output --language-output both
```

`both` writes separate files such as:

```text
sample.en.md
sample.zh.md
```

## Output

The Markdown report includes:

- Cover metadata.
- Summary & Notes.
- Chapters with chapter-level timestamps when available.
- Full transcript.

## Current Limitations

- `podcast-url` works best with direct RSS feeds or Apple Podcasts URLs.
- Spotify show pages do not reliably expose RSS. Use the publisher RSS feed when available.
- `media-url` depends on `yt-dlp`; private, region-limited, paid, or cookie-protected content may fail.
- Local files and downloaded video/audio require TOS credentials because cloud ASR needs a public or signed URL.
- OpenAI transcription remains in the codebase as a legacy/injected backend, but it is not the default product path.

## Development

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

See:

- [Development Guide](docs/development.md)
- [Current Architecture](docs/current-architecture.md)
- [Agent Instructions](AGENTS.md)
