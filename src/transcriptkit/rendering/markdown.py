from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from transcriptkit.core.errors import RenderingError
from transcriptkit.core.models import NonEarningsDocument


TEMPLATE_DIR = Path(__file__).parent / "templates"


def render_non_earnings_markdown(document: NonEarningsDocument) -> str:
    try:
        env = Environment(
            loader=FileSystemLoader(TEMPLATE_DIR),
            undefined=StrictUndefined,
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        template = env.get_template("non_earnings.md.j2")
        return template.render(doc=document).strip() + "\n"
    except Exception as exc:
        raise RenderingError("Unable to render Non-Earnings Markdown.", technical_detail=str(exc)) from exc
