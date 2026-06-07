# Video2Text

Video2Text converts local audio and video files into structured transcript reports.

Phase 1 supports local media files and renders Non-Earnings Call Markdown.

## Requirements

- Python 3.11+
- ffmpeg and ffprobe on PATH
- `OPENAI_API_KEY` for live transcription

On macOS:

```bash
brew install ffmpeg
```

On Windows, install ffmpeg and make sure `ffmpeg` and `ffprobe` are available in PowerShell.

## Usage

```powershell
python -m pip install -e ".[dev]"
video2text media-file "path\to\audio-or-video.mp4" --output-dir output
```

The output is a Markdown file that includes cover metadata, a combined summary/notes section,
chapter-level timestamps, and the complete transcript.

## Development

Python 3.11+ is required.

```powershell
python -m pip install -e ".[dev]"
pytest
```
