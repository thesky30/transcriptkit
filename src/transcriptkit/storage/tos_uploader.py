import os
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from transcriptkit.core.errors import MediaProcessingError, RecoveryHint
from transcriptkit.rendering.filenames import slugify_title
from transcriptkit.storage.base import UploadedAudio


class TosStorageUploader:
    def __init__(
        self,
        *,
        client: Any | None = None,
        expires_seconds: int | None = None,
    ) -> None:
        self.client = client
        self.expires_seconds = expires_seconds or int(os.getenv("TOS_SIGNED_URL_EXPIRES_SECONDS", "7200"))

    def upload_for_asr(self, audio_path: Path) -> UploadedAudio:
        if not audio_path.exists():
            raise MediaProcessingError(
                "Audio file for cloud ASR upload does not exist.",
                technical_detail=str(audio_path),
                recovery=RecoveryHint(message="Retry audio normalization.", action="retry"),
            )

        bucket = _required_env("TOS_BUCKET")
        prefix = os.getenv("TOS_PREFIX", "transcriptkit/tmp").strip("/")
        object_key = f"{prefix}/{uuid.uuid4().hex}/{slugify_title(audio_path.stem)}{audio_path.suffix.lower()}"
        client = self.client or _build_client()

        try:
            client.put_object_from_file(bucket, object_key, str(audio_path))
            signed = client.pre_signed_url(
                _tos_http_get_method(),
                bucket,
                object_key,
                expires=self.expires_seconds,
            )
        except MediaProcessingError:
            raise
        except Exception as exc:
            raise MediaProcessingError(
                "TOS upload or signed URL generation failed.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Check TOS credentials and bucket permissions.", action="retry"),
            ) from exc

        expires_at = datetime.now(UTC) + timedelta(seconds=self.expires_seconds)
        return UploadedAudio(
            url=signed.signed_url,
            bucket=bucket,
            object_key=object_key,
            expires_at=expires_at,
            cleanup=lambda: _delete_object(client, bucket, object_key),
        )


def _required_env(name: str) -> str:
    value = os.getenv(name)
    if value:
        return value
    raise MediaProcessingError(
        "TOS storage configuration is incomplete.",
        technical_detail=name,
        recovery=RecoveryHint(
            message=(
                "Set TOS_ACCESS_KEY, TOS_SECRET_KEY, TOS_ENDPOINT, TOS_REGION, "
                "and TOS_BUCKET before running cloud ASR for local files."
            ),
            action="set_tos_credentials",
        ),
    )


def _build_client() -> Any:
    ak = _required_env("TOS_ACCESS_KEY")
    sk = _required_env("TOS_SECRET_KEY")
    endpoint = _required_env("TOS_ENDPOINT")
    region = _required_env("TOS_REGION")
    try:
        import tos
    except ImportError as exc:
        raise MediaProcessingError(
            "TOS Python SDK is not installed.",
            recovery=RecoveryHint(message='Install dependencies with python -m pip install -e ".[dev]".', action="install"),
        ) from exc
    return tos.TosClientV2(ak, sk, endpoint, region)


def _tos_http_get_method() -> Any:
    try:
        import tos

        return tos.HttpMethodType.Http_Method_Get
    except ImportError:
        return "GET"


def _delete_object(client: Any, bucket: str, object_key: str) -> None:
    try:
        client.delete_object(bucket, object_key)
    except Exception:
        return
