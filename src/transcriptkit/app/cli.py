from pathlib import Path

import typer

from transcriptkit.core.enums import LanguageOption
from transcriptkit.core.errors import TranscriptKitError
from transcriptkit.core.models import RenderedOutput
from transcriptkit.core.pipeline import (
    run_media_file_pipeline,
    run_media_url_pipeline,
    run_podcast_url_pipeline,
)


app = typer.Typer(help="Convert media files into structured transcript reports.")


@app.callback()
def main() -> None:
    pass


@app.command("media-file")
def media_file(
    path: Path = typer.Argument(..., help="Local audio or video file."),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory."),
    language_output: LanguageOption = typer.Option(
        LanguageOption.ORIGINAL,
        "--language-output",
        help="Output language: original, zh, or both.",
    ),
) -> None:
    try:
        output = run_media_file_pipeline(
            path,
            output_dir,
            language_option=language_output,
            use_cloud_asr=True,
        )
    except TranscriptKitError as exc:
        _exit_with_error(exc)

    _echo_output(output)


@app.command("media-url")
def media_url(
    url: str = typer.Argument(..., help="Audio or video URL supported by yt-dlp."),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory."),
    language_output: LanguageOption = typer.Option(
        LanguageOption.ORIGINAL,
        "--language-output",
        help="Output language: original, zh, or both.",
    ),
) -> None:
    try:
        output = run_media_url_pipeline(
            url,
            output_dir,
            language_option=language_output,
            use_cloud_asr=True,
        )
    except TranscriptKitError as exc:
        _exit_with_error(exc)

    _echo_output(output)


@app.command("podcast-url")
def podcast_url(
    url: str = typer.Argument(..., help="Podcast RSS feed URL or supported podcast page URL."),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory."),
    language_output: LanguageOption = typer.Option(
        LanguageOption.ORIGINAL,
        "--language-output",
        help="Output language: original, zh, or both.",
    ),
) -> None:
    try:
        output = run_podcast_url_pipeline(
            url,
            output_dir,
            language_option=language_output,
            use_cloud_asr=True,
        )
    except TranscriptKitError as exc:
        _exit_with_error(exc)

    _echo_output(output)


def _echo_output(output: RenderedOutput) -> None:
    typer.echo(str(output.primary_file))
    for path in output.secondary_files:
        typer.echo(str(path))


def _exit_with_error(exc: TranscriptKitError) -> None:
    typer.echo(f"Error: {exc.message}", err=True)
    if exc.recovery is not None:
        typer.echo(f"Hint: {exc.recovery.message}", err=True)
    if exc.technical_detail:
        typer.echo(f"Detail: {exc.technical_detail}", err=True)
    raise typer.Exit(code=1) from exc
