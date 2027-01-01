"""
generator/draft.py — Assemble all data and render the Jinja2 Markdown template.
"""

from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

from liturgical.calendar import (
    format_date,
    get_lords_day,
    get_week_name,
    get_liturgical_season,
    get_ordinal_day,
    get_upcoming_sundays,
    _liturgical_year,
)
from catechisms.loader import load_catechism, get_lords_day_content, get_rotation_number
from lectionary.rcl import get_readings, get_rcl_year_letter

_TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


def generate_draft(target: date) -> str:
    """
    Generate a Markdown draft for the given Sunday and return it as a string.
    """
    import yaml
    config_path = Path(__file__).parent.parent / "config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)

    upcoming_count = config.get("upcoming_weeks_count", 4)
    lit_year = _liturgical_year(target)

    # --- Catechism ---
    lords_day_num = get_lords_day(target)
    catechism_data = load_catechism(target.year)
    questions = get_lords_day_content(
        catechism_data, lords_day_num, get_rotation_number(target)
    )

    # --- Lectionary ---
    readings = get_readings(target)
    rcl_year = get_rcl_year_letter(target)

    # --- Feast / fast notes from lectionary data ---
    feast_note = readings.get("feast", "")
    fast_note  = readings.get("fast", "")

    # --- Liturgical context ---
    week_name         = get_week_name(target)
    liturgical_season = get_liturgical_season(target)
    ordinal_day       = get_ordinal_day(target)
    upcoming_weeks    = get_upcoming_sundays(target, upcoming_count)

    # --- Render ---
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    template = env.get_template("dispatch.md.j2")

    return template.render(
        lords_day=lords_day_num,
        date_formatted=format_date(target),
        week_name=week_name,
        liturgical_season=liturgical_season,
        ordinal_day=ordinal_day,
        liturgical_year_label=str(lit_year),
        catechism_name=catechism_data["name"],
        questions=questions,
        readings=readings,
        rcl_year=rcl_year,
        feast_note=feast_note,
        fast_note=fast_note,
        upcoming_weeks=upcoming_weeks,
    )
    