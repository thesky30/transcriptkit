import re


WINDOWS_RESERVED_NAMES = {
    "con",
    "prn",
    "aux",
    "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}


def slugify_title(title: str) -> str:
    chars: list[str] = []
    last_was_separator = False
    for char in title.strip().lower():
        if char.isalnum() or "\u4e00" <= char <= "\u9fff":
            chars.append(char)
            last_was_separator = False
        elif not last_was_separator:
            chars.append("-")
            last_was_separator = True

    slug = "".join(chars).strip("-")[:120].strip("-") or "untitled"
    if slug in WINDOWS_RESERVED_NAMES:
        return f"file-{slug}"
    return slug


def build_output_filename(title: str, language: str = "en") -> str:
    suffix = "zh" if language.lower().startswith("zh") else "en"
    return f"{slugify_title(title)}.{suffix}.md"

