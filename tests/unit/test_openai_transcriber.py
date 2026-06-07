import os

import pytest

from transcriptkit.core.errors import TranscriptionError
from transcriptkit.transcription.openai_transcriber import (
    MAX_TRANSCRIPTION_UPLOAD_BYTES,
    OpenAITranscriber,
)


class FakeTranscriptions:
    def __init__(self):
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return " Transcribed text. "


class FakeAudio:
    def __init__(self):
        self.transcriptions = FakeTranscriptions()


class FakeClient:
    def __init__(self):
        self.audio = FakeAudio()


def test_openai_transcriber_requires_api_key_without_injected_client(tmp_path, monkeypatch):
    audio = tmp_path / "audio.mp3"
    audio.write_bytes(b"audio")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(TranscriptionError, match="OPENAI_API_KEY is not set"):
        OpenAITranscriber().transcribe(audio)


def test_openai_transcriber_uses_injected_client(tmp_path, monkeypatch):
    audio = tmp_path / "audio.mp3"
    audio.write_bytes(b"audio")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    client = FakeClient()

    transcript = OpenAITranscriber(client=client).transcribe(audio)

    assert transcript.text == "Transcribed text."
    call = client.audio.transcriptions.calls[0]
    assert call["model"] == "gpt-4o-mini-transcribe"
    assert call["response_format"] == "text"


def test_openai_transcriber_rejects_large_audio(tmp_path, monkeypatch):
    audio = tmp_path / "audio.mp3"
    audio.write_bytes(b"0" * (MAX_TRANSCRIPTION_UPLOAD_BYTES + 1))
    monkeypatch.setenv("OPENAI_API_KEY", "test")

    with pytest.raises(TranscriptionError, match="Audio file is too large"):
        OpenAITranscriber().transcribe(audio)


def test_openai_transcriber_accepts_environment_api_key_with_fake_client(tmp_path, monkeypatch):
    audio = tmp_path / "audio.mp3"
    audio.write_bytes(b"audio")
    monkeypatch.setenv("OPENAI_API_KEY", "test")

    transcript = OpenAITranscriber(client=FakeClient()).transcribe(audio)

    assert transcript.text == "Transcribed text."
    assert os.getenv("OPENAI_API_KEY") == "test"

