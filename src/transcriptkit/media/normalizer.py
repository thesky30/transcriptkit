from pathlib import Path

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint
from transcriptkit.media.ffmpeg import run_ffmpeg_normalize
from transcriptkit.rendering.filenames import slugify_title


def normalize_audio(input_path: Path, output_dir: Path) -> Path:
    if not input_path.exists():
        raise MediaProcessingError(
            "Media file does not exist.",
            technical_detail=str(input_path),
            recovery=RecoveryHint(message="Choose an existing audio or video file.", action="choose_file"),
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{slugify_title(input_path.stem)}.normalized.mp3"
    run_ffmpeg_normalize(input_path, output_path)
    if not output_path.exists():
        raise MediaProcessingError(
            "Audio normalization did not produce an output file.",
            technical_detail=str(output_path),
            recovery=RecoveryHint(message="Check ffmpeg and the media file.", action="retry"),
        )
    return output_path

