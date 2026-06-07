import pytest

from transcriptkit.core.errors import MediaProcessingError
from transcriptkit.storage.tos_uploader import TosStorageUploader


class FakeSignedUrl:
    signed_url = "https://bucket.tos-cn-beijing.volces.com/transcriptkit/tmp/audio.mp3?signature=abc"


class FakeTosClient:
    def __init__(self):
        self.uploads = []
        self.presigns = []
        self.deletes = []

    def put_object_from_file(self, bucket, key, file_name):
        self.uploads.append((bucket, key, file_name))

    def pre_signed_url(self, method, bucket, key, expires=3600):
        self.presigns.append((method, bucket, key, expires))
        return FakeSignedUrl()

    def delete_object(self, bucket, key):
        self.deletes.append((bucket, key))


def test_tos_storage_uploader_requires_configuration(monkeypatch, tmp_path):
    audio = tmp_path / "audio.mp3"
    audio.write_bytes(b"audio")
    for key in [
        "TOS_ACCESS_KEY",
        "TOS_SECRET_KEY",
        "TOS_ENDPOINT",
        "TOS_REGION",
        "TOS_BUCKET",
    ]:
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(MediaProcessingError, match="TOS storage configuration is incomplete"):
        TosStorageUploader().upload_for_asr(audio)


def test_tos_storage_uploader_uploads_file_and_returns_signed_url(monkeypatch, tmp_path):
    audio = tmp_path / "My Audio.mp3"
    audio.write_bytes(b"audio")
    client = FakeTosClient()
    monkeypatch.setenv("TOS_ACCESS_KEY", "ak")
    monkeypatch.setenv("TOS_SECRET_KEY", "sk")
    monkeypatch.setenv("TOS_ENDPOINT", "tos-cn-beijing.volces.com")
    monkeypatch.setenv("TOS_REGION", "cn-beijing")
    monkeypatch.setenv("TOS_BUCKET", "bucket")
    monkeypatch.setenv("TOS_PREFIX", "transcriptkit/tmp")

    uploaded = TosStorageUploader(client=client, expires_seconds=7200).upload_for_asr(audio)

    assert uploaded.url == FakeSignedUrl.signed_url
    assert uploaded.bucket == "bucket"
    assert uploaded.object_key.startswith("transcriptkit/tmp/")
    assert uploaded.object_key.endswith("/my-audio.mp3")
    assert client.uploads == [("bucket", uploaded.object_key, str(audio))]
    assert client.presigns[0][1:] == ("bucket", uploaded.object_key, 7200)

    uploaded.cleanup()

    assert client.deletes == [("bucket", uploaded.object_key)]
