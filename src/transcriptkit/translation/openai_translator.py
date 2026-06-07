import os
from typing import Any

from openai import OpenAI

from transcriptkit.core.errors import RecoveryHint, TranslationError


class OpenAIChineseTranslator:
    def __init__(self, *, model: str = "gpt-4o-mini", client: Any | None = None) -> None:
        self.model = model
        self.client = client

    def translate_markdown(self, markdown: str) -> str:
        if not os.getenv("OPENAI_API_KEY") and self.client is None:
            raise TranslationError(
                "OPENAI_API_KEY is not set.",
                recovery=RecoveryHint(
                    message="Set OPENAI_API_KEY before running Chinese translation.",
                    action="set_openai_api_key",
                ),
            )

        client = self.client or OpenAI()
        try:
            result = client.responses.create(
                model=self.model,
                input=[
                    {
                        "role": "system",
                        "content": (
                            "Translate the Markdown document into Simplified Chinese. "
                            "Preserve headings, lists, timestamps, links, and Markdown structure. "
                            "Do not add commentary."
                        ),
                    },
                    {"role": "user", "content": markdown},
                ],
            )
        except Exception as exc:
            raise TranslationError(
                "OpenAI translation failed.",
                technical_detail=str(exc),
                recovery=RecoveryHint(message="Retry or check your OpenAI account.", action="retry"),
            ) from exc

        output_text = getattr(result, "output_text", None)
        if isinstance(output_text, str):
            return output_text.strip() + "\n"
        return str(result).strip() + "\n"
