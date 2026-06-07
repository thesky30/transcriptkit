from typing import Protocol


class Translator(Protocol):
    def translate_markdown(self, markdown: str) -> str:
        """Translate a Markdown document while preserving its structure."""
