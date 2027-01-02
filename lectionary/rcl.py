"""
lectionary/rcl.py — Map a date to its Revised Common Lectionary readings.
"""

import json
import re
from pathlib import Path
from datetime import date, timedelta

from liturgical.calendar import get_week_id

_DATA_DIR = Path(__file__).parent / "data"


def get_rcl_year_letter(target: date) -> str:
    """
    Return the RCL year letter ('A', 'B', or 'C') for a given Sunday.
    Year A begins on the First Sunday of Advent when (advent_start.year % 3 == 1).
    Cycle: 2022→A, 2023→B, 2024→C, 2025→A, 2026→B ...
    But the liturgical year is identified by the Advent that *starts* it:
      Advent 2025 (starts Nov 30, 2025) → Year A → covers through Nov 28, 2026.
    """
    from liturgical.calendar import first_advent, _liturgical_year
    lit_year = _liturgical_year(target)
    # The Advent that started this liturgical year is in lit_year - 1
    advent_year = lit_year - 1
    # Year A cycle: advent_year % 3 == 1  (2022, 2025, 2028 …)
    cycle = advent_year % 3
    return {0: "A", 1: "B", 2: "C"}[cycle]


def _load_year_data(letter: str) -> dict:
    path = _DATA_DIR / f"year_{letter.lower()}.json"
    if not path.exists():
        raise FileNotFoundError(f"RCL data file not found: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_readings(target: date) -> dict:
    """
    Return the RCL readings dict for the given Sunday.
    Keys: 'name', 'old_testament', 'psalm', 'epistle', 'gospel'.
    Returns a dict with empty strings if the week_id is not found.
    """
    year_letter = get_rcl_year_letter(target)
    data = _load_year_data(year_letter)
    week_id = get_week_id(target)
    if week_id not in data:
        return {
            "name": week_id,
            "old_testament": "(not found)",
            "psalm": "(not found)",
            "epistle": "(not found)",
            "gospel": "(not found)",
        }
    return data[week_id]


def get_week_readings(target: date) -> list[dict]:
    """
    Return the readings for the seven days starting on `target`, each as
    {'day': 'SUNDAY', 'readings': 'Micah 5:2-5; Psalm 80:1-7; ...'}.
    Weekdays with no entry in daily.json are marked for filling in by hand.
    """
    sunday = get_readings(target)
    keys = ("old_testament", "psalm", "epistle", "gospel")
    # "Psalm 126 (or Luke 1:46b-55)" -> "Psalm 126 or Luke 1:46b-55"
    first = "; ".join(re.sub(r"\(or ([^()]*(?:\([^()]*\)[^()]*)*)\)", r"or \1", sunday[k]) for k in keys)

    with open(_DATA_DIR / "daily.json", encoding="utf-8") as f:
        daily = json.load(f)

    week = [{"day": f"{target:%A}".upper(), "readings": first}]
    for offset in range(1, 7):
        day = target + timedelta(days=offset)
        week.append({
            "day": f"{day:%A}".upper(),
            "readings": daily.get(day.isoformat(), "[Add readings]"),
        })
    return week
