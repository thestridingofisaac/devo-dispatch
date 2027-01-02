"""
generator/draft.py — Assemble all data and render the Substack-ready HTML page.
"""

from datetime import date
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

from liturgical.calendar import (
    format_date,
    get_looking_ahead,
    get_lords_day,
    get_week_heading,
)
from catechisms.loader import load_catechism, get_lords_day_content, get_rotation_number
from lectionary.rcl import get_week_readings

_ROOT = Path(__file__).parent.parent


def generate_draft(target: date) -> str:
    """Generate the post for the given Sunday and return it as an HTML page."""
    with open(_ROOT / "config.yaml", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    lords_day_num = get_lords_day(target)
    catechism = load_catechism(target.year)
    questions = get_lords_day_content(
        catechism, lords_day_num, get_rotation_number(target)
    )
    week_number = (target.timetuple().tm_yday - 1) // 7 + 1

    env = Environment(
        loader=FileSystemLoader(str(_ROOT / "templates")),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.globals["Markup"] = Markup
    return env.get_template("dispatch.html.j2").render(
        title=f"Week {week_number}: {format_date(target)}",
        heading=get_week_heading(target),
        lords_day=lords_day_num,
        questions=questions,
        catechism_citation=catechism["citation"],
        week_readings=get_week_readings(target),
        looking_ahead=get_looking_ahead(target, config.get("looking_ahead_days", 14)),
    )
