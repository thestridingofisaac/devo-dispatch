"""
liturgical/calendar.py — All liturgical date math for the Devo Dispatch.
"""

from datetime import date, timedelta
import yaml
from pathlib import Path

_CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"


def _load_config() -> dict:
    with open(_CONFIG_PATH) as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# Core date computations
# ---------------------------------------------------------------------------

def easter(year: int) -> date:
    """Meeus/Jones/Butcher algorithm for Easter Sunday."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(114 + h + l - 7 * m, 31)
    return date(year, month, day + 1)


def first_advent(year: int) -> date:
    """First Sunday of Advent: the Sunday nearest to November 30 of `year`."""
    nov30 = date(year, 11, 30)
    # weekday(): Monday=0 … Sunday=6
    # We want the nearest Sunday. If nov30 is Sunday (6), use it directly.
    offset = nov30.weekday() + 1  # days since last Sunday
    if offset == 7:
        offset = 0
    nearest_sunday = nov30 - timedelta(days=offset)
    # If the nearest Sunday is before Nov 27 (i.e. more than 3 days before Nov 30),
    # move forward one week.
    if (nov30 - nearest_sunday).days > 3:
        nearest_sunday += timedelta(weeks=1)
    return nearest_sunday


def get_key_dates(year: int) -> dict:
    """Return a dict of all named liturgical dates for the given calendar year."""
    easter_date = easter(year)
    return {
        "advent_start": first_advent(year - 1),   # Advent that begins the liturgical year
        "christmas": date(year, 12, 25),
        "epiphany": date(year, 1, 6),
        "ash_wednesday": easter_date - timedelta(days=46),
        "palm_sunday": easter_date - timedelta(days=7),
        "easter": easter_date,
        "ascension": easter_date + timedelta(days=39),
        "pentecost": easter_date + timedelta(days=49),
        "trinity_sunday": easter_date + timedelta(days=56),
        "next_advent_start": first_advent(year),  # Advent that ends the liturgical year
    }


# ---------------------------------------------------------------------------
# Lord's Day numbering
# ---------------------------------------------------------------------------

def get_lords_day(target: date) -> int:
    """
    Return the Heidelberg Catechism Lord's Day number (1–52) for the given Sunday.

    Lord's Day 1 is the first Sunday of the calendar year, and the count starts
    again every year. An entry in config.yaml's lords_day_anchors overrides the
    start date for that year. A 53rd Sunday, in years that have one, repeats
    Lord's Day 1.
    """
    anchors = _load_config().get("lords_day_anchors") or {}

    def start_of(year: int) -> date:
        if year in anchors:
            return date.fromisoformat(str(anchors[year]))
        jan1 = date(year, 1, 1)
        return jan1 + timedelta(days=(6 - jan1.weekday()) % 7)

    start = start_of(target.year)
    if target < start:  # a weekday before the year's first Sunday
        start = start_of(target.year - 1)
    return (target - start).days // 7 % 52 + 1


# ---------------------------------------------------------------------------
# Week identification
# ---------------------------------------------------------------------------

def _liturgical_year(target: date) -> int:
    """
    Return the liturgical year integer for a given date.
    The liturgical year starts on First Advent and ends the day before the next First Advent.
    E.g. Nov 30, 2025 (First Advent) through Nov 28, 2026 → liturgical year 2026.
    """
    year = target.year
    if target >= first_advent(year):
        return year + 1
    return year


def get_week_id(target: date) -> str:
    """
    Return a canonical week ID string, e.g. 'advent_1', 'lent_3', 'easter_2',
    'pentecost_14', 'christmas_1', 'epiphany_3'.
    """
    year = _liturgical_year(target)
    kd = get_key_dates(year)

    advent_start = kd["advent_start"]       # e.g. 2025-11-30 for liturgical year 2026
    next_advent   = kd["next_advent_start"] # e.g. 2026-11-29
    epiphany      = kd["epiphany"]          # e.g. 2026-01-06
    ash_wed       = kd["ash_wednesday"]
    palm_sunday   = kd["palm_sunday"]
    easter_date   = kd["easter"]
    pentecost     = kd["pentecost"]
    trinity       = kd["trinity_sunday"]

    # Advent ends Dec 24 of the same calendar year as advent_start
    advent_end    = date(advent_start.year, 12, 24)
    # Christmas runs Dec 25 (advent_start.year) → Jan 5 (epiphany eve)
    christmas     = date(advent_start.year, 12, 25)
    christmas_end = epiphany - timedelta(days=1)

    # --- Advent ---
    if advent_start <= target <= advent_end:
        week_num = (target - advent_start).days // 7 + 1
        return f"advent_{week_num}"

    # --- Christmas ---
    if christmas <= target <= christmas_end:
        if target == christmas:
            return "christmas_day"
        week_num = (target - christmas).days // 7 + 1
        return f"christmas_{week_num}"

    # --- Epiphany ---
    epiphany_end = ash_wed - timedelta(days=1)
    if epiphany <= target <= epiphany_end:
        if target == epiphany:
            return "epiphany_day"
        days_to_first = (6 - epiphany.weekday()) % 7
        first_epiphany_sunday = epiphany + timedelta(days=days_to_first)
        if target < first_epiphany_sunday:
            return "epiphany_day"
        week_num = (target - first_epiphany_sunday).days // 7 + 1
        return f"epiphany_{week_num}"

    # --- Lent ---
    days_to_first_lent = (6 - ash_wed.weekday()) % 7
    first_lent_sunday = ash_wed + timedelta(days=days_to_first_lent)
    if first_lent_sunday <= target <= palm_sunday:
        if target == palm_sunday:
            return "palm_sunday"
        week_num = (target - first_lent_sunday).days // 7 + 1
        return f"lent_{week_num}"

    # --- Easter season (Easter through Pentecost eve) ---
    if easter_date <= target < pentecost:
        week_num = (target - easter_date).days // 7 + 1
        return f"easter_{week_num}"

    # --- Pentecost / Trinity ---
    if target == pentecost:
        return "pentecost_day"
    if target == trinity:
        return "trinity_sunday"

    # --- Ordinary Time (after Trinity through day before next Advent) ---
    if trinity < target < next_advent:
        week_num = (target - trinity).days // 7 + 1
        return f"pentecost_{week_num}"

    # --- Next Advent (handles Nov/Dec of same calendar year) ---
    if target >= next_advent:
        week_num = (target - next_advent).days // 7 + 1
        return f"advent_{week_num}"

    return "unknown"


def get_week_name(target: date) -> str:
    """Return a human-readable liturgical week name, e.g. 'First Sunday of Lent'."""
    _ORDINALS = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh"]

    week_id = get_week_id(target)

    if week_id == "christmas_day":
        return "Christmas Day"
    if week_id == "epiphany_day":
        return "Epiphany of the Lord"
    if week_id == "palm_sunday":
        return "Palm Sunday"
    if week_id == "pentecost_day":
        return "Day of Pentecost"
    if week_id == "trinity_sunday":
        return "Trinity Sunday"

    prefix, _, num = week_id.rpartition("_")
    n = int(num)
    ordinal = _ORDINALS[n - 1] if n <= len(_ORDINALS) else f"{n}th"

    season_names = {
        "advent": "Sunday of Advent",
        "christmas": "Sunday after Christmas",
        "epiphany": "Sunday after Epiphany",
        "lent": "Sunday of Lent",
        "easter": "Sunday of Easter",
        "pentecost": "Sunday after Pentecost",
    }

    if prefix in season_names:
        return f"{ordinal} {season_names[prefix]}"

    return week_id.replace("_", " ").title()


def get_liturgical_season(target: date) -> str:
    """Return the liturgical season name, e.g. 'Advent', 'Lent', 'Ordinary Time'."""
    week_id = get_week_id(target)
    if week_id.startswith("advent"):
        return "Advent"
    if week_id in ("christmas_day",) or week_id.startswith("christmas"):
        return "Christmas"
    if week_id in ("epiphany_day",) or week_id.startswith("epiphany"):
        return "Epiphany"
    if week_id == "palm_sunday" or week_id.startswith("lent"):
        return "Lent"
    if week_id.startswith("easter"):
        return "Easter"
    if week_id in ("pentecost_day", "trinity_sunday") or week_id.startswith("pentecost"):
        return "Ordinary Time"
    return "Ordinary Time"


def get_ordinal_day(target: date) -> int:
    """Days since First Sunday of Advent (liturgical year start), 1-indexed."""
    advent_start = get_key_dates(_liturgical_year(target))["advent_start"]
    return (target - advent_start).days + 1


# ---------------------------------------------------------------------------
# Upcoming Sundays
# ---------------------------------------------------------------------------

def format_date(d: date) -> str:
    """Format as 'March 8, 2026' (no zero-padding) on any operating system."""
    return f"{d:%B} {d.day}, {d.year}"


def get_upcoming_sundays(target: date, count: int) -> list[dict]:
    """
    Return `count` Sundays after `target` (not including `target` itself),
    each as {'date': str, 'name': str}.
    """
    result = []
    current = target
    for _ in range(count):
        current += timedelta(weeks=1)
        result.append({
            "date": format_date(current),
            "name": get_week_name(current),
        })
    return result
