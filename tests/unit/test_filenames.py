from transcriptkit.rendering.filenames import build_output_filename, slugify_title


def test_slugify_title_removes_unsafe_ascii_characters():
    assert slugify_title("My Video: Episode #1!") == "my-video-episode-1"


def test_slugify_title_preserves_chinese_characters():
    assert slugify_title("英伟达 财报电话会") == "英伟达-财报电话会"


def test_slugify_title_prefixes_windows_reserved_names():
    assert slugify_title("CON") == "file-con"


def test_slugify_title_falls_back_for_blank_title():
    assert slugify_title("!!!") == "untitled"


def test_build_output_filename_uses_language_suffix():
    assert build_output_filename("My Video", "en") == "my-video.en.md"
    assert build_output_filename("中文标题", "zh-CN") == "中文标题.zh.md"

