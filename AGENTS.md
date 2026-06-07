# AGENTS.md

This file is the collaboration contract for agents and developers working in this repository.

## Project State

TranscriptKit is a Python CLI project. The current product path is:

```text
media-file / media-url / podcast-url
-> audio acquisition
-> ffmpeg normalization when local media is involved
-> Volcengine TOS temporary upload when a public audio URL is not already available
-> Volcengine Seed ASR 2.0
-> DeepSeek structured notes
-> Markdown output
```

Do not treat the older earnings-call PDF plan as active product scope. The active scope is audio/video and podcast processing.

## Default Commands

Use these commands before claiming work is complete:

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

On this Windows workspace, the bundled Python may be available at:

```powershell
C:\Users\14841\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe
```

Prefer the generic `python` / `python3.11` commands in documentation, but use the bundled Python path when running commands in the current Codex environment.

## Cross-Platform Rules

- Use `pathlib.Path` for filesystem paths.
- Do not hard-code Windows path separators.
- Keep CLI examples for both PowerShell and POSIX shells when documenting environment variables.
- ffmpeg and ffprobe must be available on PATH.
- Avoid shell-specific behavior in Python code.
- Tests must not require real cloud credentials, real TOS buckets, or paid API calls.

## Cloud Credentials

Never commit secrets. Required runtime variables for the default cloud pipeline:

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
TOS_PREFIX
TOS_SIGNED_URL_EXPIRES_SECONDS
VOLCENGINE_ASR_APP_KEY
VOLCENGINE_ASR_ACCESS_KEY
DEEPSEEK_MODEL
DEEPSEEK_BASE_URL
```

## Implementation Guidelines

- Keep adapters narrow and swappable:
  - `sources/` resolves URLs or downloads media.
  - `media/` wraps ffmpeg/ffprobe.
  - `storage/` exposes local audio to cloud ASR.
  - `transcription/` turns audio URLs/files into `Transcript`.
  - `structuring/` turns transcripts into structured documents.
  - `rendering/` writes Markdown.
- Use typed domain errors from `transcriptkit.core.errors` with recovery hints.
- Keep tests deterministic with fake clients and monkeypatches.
- Do not make real network calls in unit tests.
- For new provider integrations, add an injectable client or callable so tests can run offline.

## Git Hygiene

- Work from a clean branch.
- Do not revert unrelated user changes.
- Prefer small commits with clear messages.
- Use `.worktrees/` for isolated feature work when needed; it is gitignored.

## Documentation Hygiene

When changing behavior, update the corresponding docs:

- `README.md` for user-facing setup and commands.
- `docs/current-architecture.md` for pipeline and module boundaries.
- `docs/development.md` for environment, verification, or cross-platform workflow changes.
- `AGENTS.md` for durable collaboration rules.

## Verification Before Final Response

Before reporting success, run:

```bash
pytest -q
ruff check .
git status --short
```

If any command cannot be run, state that explicitly.
