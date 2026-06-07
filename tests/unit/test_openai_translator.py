import pytest

from transcriptkit.core.errors import TranslationError
from transcriptkit.translation.openai_translator import OpenAIChineseTranslator


class FakeResponses:
    def __init__(self):
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)

        class Result:
            output_text = "# 中文\n"

        return Result()


class FakeClient:
    def __init__(self):
        self.responses = FakeResponses()


def test_openai_chinese_translator_requires_api_key_without_injected_client(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(TranslationError, match="OPENAI_API_KEY is not set"):
        OpenAIChineseTranslator().translate_markdown("# Sample\n")


def test_openai_chinese_translator_uses_responses_api_with_fake_client(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    client = FakeClient()

    translated = OpenAIChineseTranslator(client=client).translate_markdown("# Sample\n")

    assert translated == "# 中文\n"
    call = client.responses.calls[0]
    assert call["model"] == "gpt-4o-mini"
    assert call["input"][1]["content"] == "# Sample\n"
