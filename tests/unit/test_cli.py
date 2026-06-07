from pathlib import Path

from typer.testing import CliRunner

from transcriptkit.app.cli import app
from transcriptkit.core.errors import MediaProcessingError, RecoveryHint
from transcriptkit.core.models import RenderedOutput


runner = CliRunner()


def test_media_file_command_prints_output_path(monkeypatch, tmp_path):
    expected = tmp_path / "out" / "sample.en.md"

    def fake_pipeline(path, output_dir, language_option="original", use_cloud_asr=True):
        assert path == Path("sample.mp4")
        assert output_dir == tmp_path / "out"
        assert language_option == "original"
        assert use_cloud_asr is True
        return RenderedOutput(primary_file=expected)

    monkeypatch.setattr("transcriptkit.app.cli.run_media_file_pipeline", fake_pipeline)

    result = runner.invoke(app, ["media-file", "sample.mp4", "--output-dir", str(tmp_path / "out")])

    assert result.exit_code == 0
    assert str(expected) in result.stdout


def test_media_file_command_prints_recovery_hint(monkeypatch):
    def fake_pipeline(path, output_dir, language_option="original", use_cloud_asr=True):
        raise MediaProcessingError(
            "Media file does not exist.",
            recovery=RecoveryHint(message="Choose an existing audio or video file.", action="choose_file"),
        )

    monkeypatch.setattr("transcriptkit.app.cli.run_media_file_pipeline", fake_pipeline)

    result = runner.invoke(app, ["media-file", "missing.mp4"])

    assert result.exit_code == 1
    assert "Error: Media file does not exist." in result.stderr
    assert "Hint: Choose an existing audio or video file." in result.stderr


def test_media_url_command_prints_output_path(monkeypatch, tmp_path):
    expected = tmp_path / "out" / "sample.en.md"

    def fake_pipeline(url, output_dir, language_option="original", use_cloud_asr=True):
        assert url == "https://example.com/watch"
        assert output_dir == tmp_path / "out"
        assert language_option == "original"
        assert use_cloud_asr is True
        return RenderedOutput(primary_file=expected)

    monkeypatch.setattr("transcriptkit.app.cli.run_media_url_pipeline", fake_pipeline)

    result = runner.invoke(
        app,
        ["media-url", "https://example.com/watch", "--output-dir", str(tmp_path / "out")],
    )

    assert result.exit_code == 0
    assert str(expected) in result.stdout


def test_podcast_url_command_prints_output_path(monkeypatch, tmp_path):
    expected = tmp_path / "out" / "episode-one.en.md"

    def fake_pipeline(url, output_dir, language_option="original", use_cloud_asr=True):
        assert url == "https://example.com/feed.xml"
        assert output_dir == tmp_path / "out"
        assert language_option == "original"
        assert use_cloud_asr is True
        return RenderedOutput(primary_file=expected)

    monkeypatch.setattr("transcriptkit.app.cli.run_podcast_url_pipeline", fake_pipeline)

    result = runner.invoke(
        app,
        ["podcast-url", "https://example.com/feed.xml", "--output-dir", str(tmp_path / "out")],
    )

    assert result.exit_code == 0
    assert str(expected) in result.stdout


def test_media_file_command_accepts_language_output(monkeypatch, tmp_path):
    expected = tmp_path / "out" / "sample.en.md"
    zh_expected = tmp_path / "out" / "sample.zh.md"

    def fake_pipeline(path, output_dir, language_option="original", use_cloud_asr=True):
        assert language_option == "both"
        assert use_cloud_asr is True
        return RenderedOutput(primary_file=expected, secondary_files=[zh_expected])

    monkeypatch.setattr("transcriptkit.app.cli.run_media_file_pipeline", fake_pipeline)

    result = runner.invoke(
        app,
        ["media-file", "sample.mp4", "--output-dir", str(tmp_path / "out"), "--language-output", "both"],
    )

    assert result.exit_code == 0
    assert str(expected) in result.stdout
    assert str(zh_expected) in result.stdout
