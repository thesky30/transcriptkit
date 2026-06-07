from enum import StrEnum


class SourceMode(StrEnum):
    NON_EARNINGS = "non_earnings"


class InputType(StrEnum):
    FILE = "file"


class LanguageOption(StrEnum):
    ORIGINAL = "original"
    ZH = "zh"
    BOTH = "both"
    ORIGINAL_ONLY = "original"

