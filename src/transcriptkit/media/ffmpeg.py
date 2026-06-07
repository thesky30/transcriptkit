import json
import subprocess
from pathlib import Path

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint


def probe_duration(path: Path) -> float | None:
    if not path.exists():
        raise MediaProcessingError(
            "Media file does not exist.",
            technical_detail=str(path),
            recovery=RecoveryHint(message="Choose an existing audio or video file.", action="choose_file"),
        )

    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
    except FileNotFoundError as exc:
        raise MediaProcessingError(
            "ffprobe was not found.",
            recovery=RecoveryHint(message="Install ffmpeg and ffprobe.", action="install_ffmpeg"),
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise MediaProcessingError(
            "Unable to inspect media duration.",
            technical_detail=exc.stderr,
            recovery=RecoveryHint(message="Try another media file.", action="choose_file"),
        ) from exc

    try:
        duration = json.loads(result.stdout).get("format", {}).get("duration")
        return float(duration) if duration is not None else None
    except (TypeError, ValueError, json.JSONDecodeError):
        return None


def run_ffmpeg_normalize(input_path: Path, output_path: Path) -> None:
    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(input_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-b:a",
        "64k",
        str(output_path),
    ]
    try:
        subprocess.run(command, capture_output=True, text=True, check=True)
    except FileNotFoundError as exc:
        raise MediaProcessingError(
            "ffmpeg was not found.",
            recovery=RecoveryHint(message="Install ffmpeg.", action="install_ffmpeg"),
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise MediaProcessingError(
            "Unable to normalize media audio.",
            technical_detail=exc.stderr,
            recovery=RecoveryHint(message="Try another media file.", action="choose_file"),
        ) from exc

