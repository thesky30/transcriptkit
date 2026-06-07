# Development Guide

## Supported Development Platforms

The project should work on:

- Windows 10/11 with PowerShell.
- macOS with Homebrew.
- Linux with apt or equivalent package manager.

The code should use cross-platform Python APIs, especially `pathlib.Path`, and avoid hard-coded shell or path assumptions.

## Setup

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

## Cloud Environment

PowerShell:

```powershell
$env:VOLCENGINE_ASR_API_KEY="..."
$env:DEEPSEEK_API_KEY="..."
$env:TOS_ACCESS_KEY="..."
$env:TOS_SECRET_KEY="..."
$env:TOS_ENDPOINT="tos-cn-beijing.volces.com"
$env:TOS_REGION="cn-beijing"
$env:TOS_BUCKET="your-bucket"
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
```

Never commit real credentials or generated signed URLs.

## Verification

Run these before committing or handing off work:

```bash
pytest -q
ruff check .
```

The unit tests use fake clients and must not call real Volcengine, TOS, DeepSeek, OpenAI, YouTube, or Bilibili services.

## Manual Smoke Tests

With real cloud credentials:

```bash
transcriptkit podcast-url "https://example.com/feed.xml" --output-dir output
transcriptkit media-file "sample.mp4" --output-dir output
transcriptkit media-url "https://www.youtube.com/watch?v=..." --output-dir output
```

Check:

- Output Markdown exists.
- Cover includes source platform and URL/file path.
- Summary & Notes is populated by DeepSeek.
- Full transcript is present.
- Temporary TOS object is deleted or covered by lifecycle rules.

## Temporary Storage Policy

The TOS uploader uses:

```text
TOS_PREFIX=transcriptkit/tmp
TOS_SIGNED_URL_EXPIRES_SECONDS=7200
```

Recommended bucket setup:

- Keep the bucket private.
- Allow the project credentials to put, get/sign, and delete only under `transcriptkit/tmp/`.
- Configure lifecycle cleanup for `transcriptkit/tmp/` in case best-effort deletion fails.

## Cross-Platform Notes

- Use forward-slash examples for POSIX docs and escaped backslashes only in PowerShell examples.
- Do not assume case-sensitive filesystems.
- Do not assume `python` points to Python 3.11 on macOS/Linux; document `python3.11` where useful.
- Avoid adding generated files under `output/`, `_work/`, `_downloads/`, caches, or `.worktrees/`.

## Historical Docs

`docs/superpowers/` contains planning artifacts from earlier exploration. Some of those plans mention deprecated PDF-first scope. Current behavior is documented in `docs/current-architecture.md`.
