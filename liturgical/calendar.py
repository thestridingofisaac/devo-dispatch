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
    """
    Return a human-readable liturgical week name, e.g. 'First Sunday in Lent'.
    Sundays with a name of their own ('Transfiguration Sunday') use that instead.
    """
    _ORDINALS = (
        "First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh "
        "Twelfth Thirteenth Fourteenth Fifteenth Sixteenth Seventeenth Eighteenth "
        "Nineteenth Twentieth Twenty-First Twenty-Second Twenty-Third Twenty-Fourth "
        "Twenty-Fifth Twenty-Sixth Twenty-Seventh Twenty-Eighth"
    ).split()

    special = _named_sundays(_liturgical_year(target)).get(target)
    if special:
        return special

    week_id = get_week_id(target)

    if week_id == "christmas_day":
        return "Christmas Day"
    if week_id == "epiphany_day":
        return "Epiphany of the Lord"

    prefix, _, num = week_id.rpartition("_")
    n = int(num)
    ordinal = _ORDINALS[n - 1]

    season_names = {
        "advent": "Sunday in Advent",
        "christmas": "Sunday after Christmas",
        "epiphany": "Sunday after Epiphany",
        "lent": "Sunday in Lent",
        "easter": "Sunday of Easter",
        "pentecost": "Sunday after Pentecost",
    }

    if prefix in season_names:
        return f"{ordinal} {season_names[prefix]}"

    return week_id.replace("_", " ").title()


# ---------------------------------------------------------------------------
# Feasts and fasts
# ---------------------------------------------------------------------------

# Feasts that fall on the same date every year: (month, day) -> name.
_FIXED_FEASTS = {
    (1, 1): "the Circumcision of Our Lord",
    (1, 6): "the Epiphany of the Lord",
    (1, 25): "the Conversion of St. Paul",
    (2, 2): "the Presentation of the Lord",
    (3, 19): "St. Joseph",
    (3, 25): "the Annunciation of the Lord",
    (4, 25): "St. Mark the Evangelist",
    (5, 3): "Sts. Philip and James",
    (5, 14): "St. Matthias",
    (5, 31): "the Visitation",
    (6, 24): "the Nativity of St. John the Baptist",
    (6, 29): "Sts. Peter and Paul",
    (7, 3): "St. Thomas",
    (7, 22): "St. Mary Magdalene",
    (7, 25): "St. James",
    (8, 6): "the Transfiguration of the Lord",
    (8, 10): "St. Lawrence",
    (8, 24): "St. Bartholomew",
    (9, 14): "the Exaltation of the Holy Cross",
    (9, 21): "St. Matthew",
    (9, 29): "St. Michael and All Angels",
    (10, 18): "St. Luke the Evangelist",
    (10, 28): "Sts. Simon and Jude",
    (10, 31): "Reformation Day",
    (11, 1): "All Saints’ Day",
    (11, 30): "St. Andrew",
    (12, 25): "the Nativity of the Lord",
    (12, 26): "St. Stephen",
    (12, 27): "St. John the Evangelist",
    (12, 28): "the Holy Innocents",
}

# Weekday feasts and fasts important enough to share the week's heading.
_HEADING_FEASTS = {
    "the Nativity of the Lord",
    "the Epiphany of the Lord",
    "Ash Wednesday",
    "the Ascension of the Lord",
    "All Saints’ Day",
}


def _named_sundays(lit_year: int) -> dict:
    """Return {date: name} for the Sundays that have a name of their own."""
    kd = get_key_dates(lit_year)
    epiphany = kd["epiphany"]
    return {
        epiphany + timedelta(days=6 - epiphany.weekday() or 7): "Baptism of the Lord",
        kd["ash_wednesday"] - timedelta(days=3): "Transfiguration Sunday",
        kd["palm_sunday"]: "Palm Sunday",
        kd["easter"]: "Easter Sunday",
        kd["pentecost"]: "Day of Pentecost",
        kd["trinity_sunday"]: "Trinity Sunday",
        kd["next_advent_start"] - timedelta(weeks=1): "Christ the King Sunday",
    }


def get_feast(day: date) -> str:
    """Return the name of the feast or fast on `day`, or an empty string."""
    kd = get_key_dates(day.year)
    easter_date = kd["easter"]

    movable = {
        kd["ash_wednesday"]: "Ash Wednesday",
        easter_date - timedelta(days=3): "Maundy Thursday",
        easter_date - timedelta(days=2): "Good Friday",
        kd["ascension"]: "the Ascension of the Lord",
    }
    if day in movable:
        return movable[day]

    named = _named_sundays(_liturgical_year(day)).get(day)
    if named:
        return named if named.endswith("Sunday") else f"the {named}"

    # Fixed feasts give way to Holy Week and Easter Week. The Annunciation moves
    # to the Monday after; the others are left out.
    octave_end = easter_date + timedelta(weeks=1)
    if kd["palm_sunday"] <= day <= octave_end:
        return ""
    if day == octave_end + timedelta(days=1):
        if kd["palm_sunday"] <= date(day.year, 3, 25) <= octave_end:
            return "the Annunciation of the Lord"
    return _FIXED_FEASTS.get((day.month, day.day), "")


def get_week_heading(target: date) -> str:
    """
    Return the week's name plus any major feast or fast in the six days after
    it, e.g. 'Fourth Sunday in Advent / Nativity of the Lord'.
    """
    names = [get_week_name(target)]
    for offset in range(7):
        feast = get_feast(target + timedelta(days=offset))
        if feast in _HEADING_FEASTS:
            names.append(feast.removeprefix("the "))
    return " / ".join(names)


def get_looking_ahead(target: date, days: int) -> str:
    """
    Describe the feasts and fasts in the `days` days after `target`, e.g.
    'the Epiphany of the Lord (January 6) and Baptism of the Lord (January 10)'.
    Falls back to the name of the next Sunday when there are none.
    """
    upcoming = [target + timedelta(days=n) for n in range(1, days + 1)]
    items = [f"{get_feast(d)} ({d:%B} {d.day})" for d in upcoming if get_feast(d)]
    if not items:
        sunday = target + timedelta(weeks=1)
        return f"{get_week_name(sunday)} ({sunday:%B} {sunday.day})"
    if len(items) > 2:
        items = [", ".join(items[:-1]) + ",", items[-1]]
    text = " and ".join(items)
    return text[0].upper() + text[1:]


def format_date(d: date) -> str:
    """Format as 'March 8, 2026' (no zero-padding) on any operating system."""
    return f"{d:%B} {d.day}, {d.year}"
