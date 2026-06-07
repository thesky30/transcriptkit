from pathlib import Path

from transcriptkit.core.enums import LanguageOption
from transcriptkit.core.models import Transcript
from transcriptkit.core.outputs import write_non_earnings_outputs
from transcriptkit.structuring.non_earnings import build_non_earnings_document


class FakeTranslator:
    def __init__(self) -> None:
        self.inputs: list[str] = []

    def translate_markdown(self, markdown: str) -> str:
        self.inputs.append(markdown)
        return "# 样例\n\n## 摘要\n\n中文版本。\n"


def _document():
    return build_non_earnings_document(
        transcript=Transcript(text="First idea. More detail.", language="en"),
        input_path=Path("sample.mp4"),
        duration_seconds=60,
    )


def test_write_outputs_original_only_writes_one_markdown_file(tmp_path):
    result = write_non_earnings_outputs(_document(), tmp_path, language_option=LanguageOption.ORIGINAL)

    assert result.primary_file == tmp_path / "sample.en.md"
    assert result.secondary_files == []
    assert result.primary_file.read_text(encoding="utf-8").startswith("# sample\n")


def test_write_outputs_both_writes_separate_original_and_chinese_files(tmp_path):
    translator = FakeTranslator()

    result = write_non_earnings_outputs(
        _document(),
        tmp_path,
        language_option=LanguageOption.BOTH,
        translator=translator,
    )

    assert result.primary_file == tmp_path / "sample.en.md"
    assert result.secondary_files == [tmp_path / "sample.zh.md"]
    assert result.primary_file.exists()
    assert result.secondary_files[0].read_text(encoding="utf-8").startswith("# 样例\n")
    assert "# sample" in translator.inputs[0]


def test_write_outputs_zh_only_writes_chinese_file_as_primary(tmp_path):
    result = write_non_earnings_outputs(
        _document(),
        tmp_path,
        language_option=LanguageOption.ZH,
        translator=FakeTranslator(),
    )

    assert result.primary_file == tmp_path / "sample.zh.md"
    assert result.secondary_files == []
    assert not (tmp_path / "sample.en.md").exists()
