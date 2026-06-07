import json
import os
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable
from urllib.request import Request, urlopen

from transcriptkit.core.errors import RecoveryHint, TranscriptionError
from transcriptkit.core.models import Transcript


SUBMIT_URL = "https://openspeech.bytedance.com/api/v3/auc/bigmodel/submit"
QUERY_URL = "https://openspeech.bytedance.com/api/v3/auc/bigmodel/query"
SUCCESS_STATUS = "20000000"


@dataclass(frozen=True)
class HttpJsonResponse:
    headers: dict[str, str]
    body: dict[str, Any]


PostJson = Callable[[str, dict[str, Any], dict[str, str]], HttpJsonResponse]


class VolcengineSeedAsrTranscriber:
    def __init__(
        self,
        *,
        post_json: PostJson | None = None,
        resource_id: str = "volc.seedasr.auc",
        poll_interval_seconds: float = 5.0,
        max_poll_attempts: int = 120,
    ) -> None:
        self.post_json = post_json or _post_json
        self.resource_id = resource_id
        self.poll_interval_seconds = poll_interval_seconds
        self.max_poll_attempts = max_poll_attempts

    def transcribe_url(self, audio_url: str, *, language: str | None = None) -> Transcript:
        headers = self._headers(str(uuid.uuid4()))
        payload = {
            "user": {"uid": "transcriptkit"},
            "audio": {
                "url": audio_url,
                "format": _infer_audio_format(audio_url),
            },
            "request": {
                "model_name": "bigmodel",
                "enable_itn": True,
                "enable_punc": True,
                "show_utterances": True,
            },
        }
        if language:
            payload["audio"]["language"] = language

        submit_response = self.post_json(SUBMIT_URL, payload, headers)
        _ensure_status_ok(submit_response, "Volcengine ASR task submission failed.")

        for _ in range(self.max_poll_attempts):
            query_response = self.post_json(QUERY_URL, {}, headers)
            text = _extract_transcript_text(query_response.body)
            if text:
                return Transcript(text=text, language=language or "auto")
            time.sleep(self.poll_interval_seconds)

        raise TranscriptionError(
            "Volcengine ASR task did not finish in time.",
            recovery=RecoveryHint(message="Retry later or increase max poll attempts.", action="retry"),
        )

    def _headers(self, request_id: str) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "X-Api-Resource-Id": self.resource_id,
            "X-Api-Request-Id": request_id,
            "X-Api-Sequence": "-1",
        }
        api_key = os.getenv("VOLCENGINE_ASR_API_KEY")
        if api_key:
            headers["X-Api-Key"] = api_key
            return headers

        app_key = os.getenv("VOLCENGINE_ASR_APP_KEY")
        access_key = os.getenv("VOLCENGINE_ASR_ACCESS_KEY")
        if app_key and access_key:
            headers["X-Api-App-Key"] = app_key
            headers["X-Api-Access-Key"] = access_key
            return headers

        raise TranscriptionError(
            "Volcengine ASR credentials are not set.",
            recovery=RecoveryHint(
                message="Set VOLCENGINE_ASR_API_KEY, or VOLCENGINE_ASR_APP_KEY and VOLCENGINE_ASR_ACCESS_KEY.",
                action="set_volcengine_credentials",
            ),
        )


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str]) -> HttpJsonResponse:
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            body_bytes = response.read()
            body = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
            return HttpJsonResponse(headers=dict(response.headers), body=body)
    except Exception as exc:
        raise TranscriptionError(
            "Volcengine ASR HTTP request failed.",
            technical_detail=str(exc),
            recovery=RecoveryHint(message="Check Volcengine credentials and network access.", action="retry"),
        ) from exc


def _ensure_status_ok(response: HttpJsonResponse, message: str) -> None:
    status_code = response.headers.get("X-Api-Status-Code")
    if status_code and status_code != SUCCESS_STATUS:
        raise TranscriptionError(
            message,
            technical_detail=response.headers.get("X-Api-Message", status_code),
            recovery=RecoveryHint(message="Check Volcengine ASR task parameters.", action="retry"),
        )


def _extract_transcript_text(body: dict[str, Any]) -> str:
    result = body.get("result")
    if not isinstance(result, dict):
        return ""
    text = result.get("text")
    if isinstance(text, str) and text.strip():
        return text.strip()

    utterances = result.get("utterances")
    if isinstance(utterances, list):
        parts = [item.get("text", "").strip() for item in utterances if isinstance(item, dict)]
        return "\n".join(part for part in parts if part)
    return ""


def _infer_audio_format(audio_url: str) -> str:
    suffix = Path(audio_url.split("?", 1)[0]).suffix.lower().lstrip(".")
    if suffix in {"wav", "mp3", "ogg"}:
        return suffix
    return "mp3"
