from pathlib import Path

from pydantic import BaseModel, Field

from transcriptkit.core.enums import InputType, LanguageOption, SourceMode


class MediaInput(BaseModel):
    mode: SourceMode = SourceMode.NON_EARNINGS
    input_type: InputType = InputType.FILE
    raw_value: str
    language_option: LanguageOption = LanguageOption.ORIGINAL_ONLY


class MediaMetadata(BaseModel):
    mode: SourceMode = SourceMode.NON_EARNINGS
    source_type: str = "local_media"
    platform: str = "local_file"
    source_url: str | None = None
    original_path: Path
    title: str
    creator: str | None = None
    publish_date: str | None = None
    duration_seconds: float | None = None
    language: str = "en"
    content_type: str = "media"


class Transcript(BaseModel):
    text: str
    language: str = "en"


class Chapter(BaseModel):
    title: str
    timestamp_range: str | None = None
    summary: str
    key_points: list[str] = Field(default_factory=list)
    transcript: str


class SummaryNotes(BaseModel):
    one_sentence_summary: str
    core_theme: str
    key_takeaways: list[str] = Field(default_factory=list)
    important_arguments: list[str] = Field(default_factory=list)
    examples: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    notable_quotes: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


class NonEarningsDocument(BaseModel):
    metadata: MediaMetadata
    summary_notes: SummaryNotes
    chapters: list[Chapter]
    full_transcript: str


class RenderedOutput(BaseModel):
    primary_file: Path
    secondary_files: list[Path] = Field(default_factory=list)
    language: str = "en"
    format: str = "markdown"

