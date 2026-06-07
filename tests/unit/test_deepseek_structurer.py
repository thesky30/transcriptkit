from pathlib import Path

import pytest

from transcriptkit.core.errors import RenderingError
from transcriptkit.core.models import Transcript
from transcriptkit.structuring.deepseek_structurer import DeepSeekNonEarningsStructurer


class FakeCompletions:
    def __init__(self):
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)

        class Message:
            content = """{
              "one_sentence_summary": "一句话总结。",
              "core_theme": "核心主题。",
              "key_takeaways": ["要点一", "要点二"],
              "chapters": [
                {
                  "title": "第一部分",
                  "timestamp_range": "00:00:00-00:01:00",
                  "summary": "章节摘要。",
                  "key_points": ["观点一"],
                  "transcript": "原文片段。"
                }
              ]
            }"""

        class Choice:
            message = Message()

        class Response:
            choices = [Choice()]

        return Response()


class FakeChat:
    def __init__(self):
        self.completions = FakeCompletions()


class FakeClient:
    def __init__(self):
        self.chat = FakeChat()


def test_deepseek_structurer_requires_api_key_without_client(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    with pytest.raises(RenderingError, match="DEEPSEEK_API_KEY is not set"):
        DeepSeekNonEarningsStructurer().structure(
            transcript=Transcript(text="hello"),
            input_path=Path("sample.mp3"),
            title="Sample",
        )


def test_deepseek_structurer_builds_document_from_json(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    client = FakeClient()

    document = DeepSeekNonEarningsStructurer(client=client).structure(
        transcript=Transcript(text="原始转写。", language="zh"),
        input_path=Path("episode.mp3"),
        title="Episode",
        platform="podcast_rss",
        source_type="podcast_rss",
        source_url="https://example.com/feed.xml",
        duration_seconds=60,
    )

    assert document.metadata.title == "Episode"
    assert document.metadata.platform == "podcast_rss"
    assert document.summary_notes.one_sentence_summary == "一句话总结。"
    assert document.chapters[0].title == "第一部分"
    assert document.full_transcript == "原始转写。"
    call = client.chat.completions.calls[0]
    assert call["response_format"] == {"type": "json_object"}
    assert call["model"] == "deepseek-chat"
