# Video2Text

Video2Text converts local audio and video files into structured transcript reports.

Phase 1 supports local media files and media URLs, then renders Non-Earnings Call Markdown.

## Requirements

- Python 3.11+
- ffmpeg and ffprobe on PATH
- `OPENAI_API_KEY` for live transcription
- yt-dlp is installed with the Python package and powers media URL downloads

On macOS:

```bash
brew install ffmpeg
```

On Windows, install ffmpeg and make sure `ffmpeg` and `ffprobe` are available in PowerShell.

## Usage

```powershell
python -m pip install -e ".[dev]"
video2text media-file "path\to\audio-or-video.mp4" --output-dir output
video2text media-url "https://www.youtube.com/watch?v=..." --output-dir output
video2text podcast-url "https://example.com/feed.xml" --output-dir output
video2text podcast-url "https://podcasts.apple.com/us/podcast/example/id123456789" --output-dir output
video2text media-file "path\to\audio-or-video.mp4" --output-dir output --language-output both
```

The output is a Markdown file that includes cover metadata, a combined summary/notes section,
chapter-level timestamps, and the complete transcript.

`media-url` uses yt-dlp, so it can support many public audio/video sites, including YouTube
and Bilibili when the link is accessible from the current network environment.

`podcast-url` accepts a direct podcast RSS feed URL, Apple Podcasts show URL, or a podcast
page that exposes an RSS `<link rel="alternate">`. It uses the RSS enclosure URL with
Volcengine Seed ASR 2.0 (`volc.seedasr.auc`) and DeepSeek structuring by default. Spotify show
pages do not expose RSS, so use the publisher's RSS feed when available.

Required cloud credentials:

- `VOLCENGINE_ASR_API_KEY`, or legacy `VOLCENGINE_ASR_APP_KEY` plus `VOLCENGINE_ASR_ACCESS_KEY`
- `DEEPSEEK_API_KEY`
- For local files and downloaded videos: `TOS_ACCESS_KEY`, `TOS_SECRET_KEY`, `TOS_ENDPOINT`,
  `TOS_REGION`, `TOS_BUCKET`

`media-file` and `media-url` normalize audio locally, upload the normalized audio to TOS,
generate a temporary signed download URL, submit that URL to Volcengine ASR, and then delete the
temporary object after the ASR request has been submitted and queried.

`--language-output` can be `original`, `zh`, or `both`. Chinese output is written as a separate
`.zh.md` file.

## Development

Python 3.11+ is required.

```powershell
python -m pip install -e ".[dev]"
pytest
```
