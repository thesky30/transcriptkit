from pathlib import Path

from transcriptkit.core.enums import LanguageOption
from transcriptkit.core.models import NonEarningsDocument, RenderedOutput
from transcriptkit.rendering.filenames import build_output_filename
from transcriptkit.rendering.markdown import render_non_earnings_markdown
from transcriptkit.translation.base import Translator
from transcriptkit.translation.openai_translator import OpenAIChineseTranslator


def write_non_earnings_outputs(
    document: NonEarningsDocument,
    output_dir: Path,
    *,
    language_option: LanguageOption | str = LanguageOption.ORIGINAL,
    translator: Translator | None = None,
) -> RenderedOutput:
    option = LanguageOption(language_option)
    output_dir.mkdir(parents=True, exist_ok=True)
    original_markdown = render_non_earnings_markdown(document)

    original_path = output_dir / build_output_filename(
        document.metadata.title,
        document.metadata.language,
    )
    zh_path = output_dir / build_output_filename(document.metadata.title, "zh")

    if option == LanguageOption.ORIGINAL:
        original_path.write_text(original_markdown, encoding="utf-8")
        return RenderedOutput(primary_file=original_path, language=document.metadata.language)

    if option == LanguageOption.ZH:
        zh_markdown = (translator or OpenAIChineseTranslator()).translate_markdown(original_markdown)
        zh_path.write_text(zh_markdown, encoding="utf-8")
        return RenderedOutput(primary_file=zh_path, language="zh")

    original_path.write_text(original_markdown, encoding="utf-8")
    zh_markdown = (translator or OpenAIChineseTranslator()).translate_markdown(original_markdown)
    zh_path.write_text(zh_markdown, encoding="utf-8")
    return RenderedOutput(primary_file=original_path, secondary_files=[zh_path], language=document.metadata.language)
