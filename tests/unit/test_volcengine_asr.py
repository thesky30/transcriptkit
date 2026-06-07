import os

import pytest

from transcriptkit.core.errors import TranscriptionError
from transcriptkit.transcription.volcengine_asr import (
    HttpJsonResponse,
    VolcengineSeedAsrTranscriber,
)


class FakePostJson:
    def __init__(self):
        self.calls = []

    def __call__(self, url, payload, headers):
        self.calls.append((url, payload, headers))
        if url.endswith("/submit"):
            return HttpJsonResponse(headers={"X-Api-Status-Code": "20000000"}, body={})
        return HttpJsonResponse(
            headers={"X-Api-Status-Code": "20000000"},
            body={"result": {"text": "火山转写结果。"}},
        )


def test_volcengine_seed_asr_requires_credentials(monkeypatch):
    monkeypatch.delenv("VOLCENGINE_ASR_API_KEY", raising=False)
    monkeypatch.delenv("VOLCENGINE_ASR_APP_KEY", raising=False)
    monkeypatch.delenv("VOLCENGINE_ASR_ACCESS_KEY", raising=False)

    with pytest.raises(TranscriptionError, match="Volcengine ASR credentials are not set"):
        VolcengineSeedAsrTranscriber().transcribe_url("https://cdn.example.com/audio.mp3")


def test_volcengine_seed_asr_submits_and_queries_audio_url(monkeypatch):
    monkeypatch.setenv("VOLCENGINE_ASR_API_KEY", "test-key")
    fake_post = FakePostJson()

    transcript = VolcengineSeedAsrTranscriber(post_json=fake_post, poll_interval_seconds=0).transcribe_url(
        "https://cdn.example.com/audio.mp3"
    )

    assert transcript.text == "火山转写结果。"
    assert transcript.language == "auto"
    submit_url, submit_payload, submit_headers = fake_post.calls[0]
    assert submit_url.endswith("/submit")
    assert submit_headers["X-Api-Key"] == "test-key"
    assert submit_headers["X-Api-Resource-Id"] == "volc.seedasr.auc"
    assert submit_payload["audio"]["url"] == "https://cdn.example.com/audio.mp3"
    assert submit_payload["audio"]["format"] == "mp3"
    assert submit_payload["request"]["model_name"] == "bigmodel"
    query_url, _, query_headers = fake_post.calls[1]
    assert query_url.endswith("/query")
    assert query_headers["X-Api-Request-Id"] == submit_headers["X-Api-Request-Id"]
    assert os.getenv("VOLCENGINE_ASR_API_KEY") == "test-key"
