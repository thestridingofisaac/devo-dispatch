"""
catechisms/loader.py — Load the correct catechism for a given year and retrieve Q&As.

Supports two catechism formats:
  - "lords_days" format (Heidelberg, Luther): {"name": ..., "lords_days": [{"number": N, "questions": [...]}]}
    Luther's entries have a "title" in place of a number, may have a "text" shown
    before the question, and have no "question" for prayers and Scripture lists.
  - "questions" format (Westminster Kids): {"name": ..., "questions": [{"number": N, ...}]}
    Rotation: one question per Sunday, cycling through all questions and carrying on
    across every year configured to use the same catechism.
"""

import json
from datetime import date, timedelta
from pathlib import Path
import yaml

_DATA_DIR = Path(__file__).parent / "data"
_CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"


def _load_config() -> dict:
    with open(_CONFIG_PATH) as f:
        return yaml.safe_load(f)


def load_catechism(year: int) -> dict:
    """Load and return the catechism data dict for the given calendar year."""
    config = _load_config()
    catechism_name = config["catechisms"].get(year)
    if catechism_name is None:
        raise ValueError(f"No catechism configured for year {year} in config.yaml.")
    path = _DATA_DIR / f"{catechism_name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Catechism data file not found: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _sundays_through(end: date) -> int:
    """Count the Sundays from January 1 of end's year through `end`, inclusive."""
    jan1 = date(end.year, 1, 1)
    first_sunday = jan1 + timedelta(days=(6 - jan1.weekday()) % 7)
    return max(0, (end - first_sunday).days // 7 + 1)


def get_rotation_number(target: date) -> int:
    """
    Return the 1-based count of Sundays on which target's catechism has been used,
    across all configured years up to and including `target`.
    """
    catechisms = _load_config()["catechisms"]
    name = catechisms.get(target.year)
    earlier = sum(
        _sundays_through(date(year, 12, 31))
        for year, other in catechisms.items()
        if year < target.year and other == name
    )
    return max(1, earlier + _sundays_through(target))


def get_lords_day_content(
    catechism_data: dict, lords_day_num: int, rotation_num: int
) -> list[dict]:
    """
    Return the list of Q&A dicts for the given Lord's Day number.
    Each dict has an 'answer', plus 'number' and 'question' or, for Luther, 'title'
    and optionally 'text' and 'question'. 'scripture' is optional.

    Supports two formats:
      - Heidelberg and Luther "lords_days": looks up by lords_day_num directly (1–52).
      - Westminster Kids "questions": rotates through 138 questions using rotation_num
        (see get_rotation_number) as a 1-based index, wrapping around modulo total questions.
    """
    # --- Heidelberg, Luther / lords_days format ---
    if "lords_days" in catechism_data:
        for ld in catechism_data["lords_days"]:
            if ld["number"] == lords_day_num:
                return ld["questions"]
        raise ValueError(f"Lord's Day {lords_day_num} not found in catechism data.")

    # --- Westminster Kids / flat questions format ---
    if "questions" in catechism_data:
        all_questions = catechism_data["questions"]
        total = len(all_questions)
        # rotation_num is 1-indexed; rotate through all questions
        idx = (rotation_num - 1) % total
        q = all_questions[idx]
        # Return as a single-item list to keep template compatibility
        return [{
            "number": q["number"],
            "question": q["question"],
            "answer": q["answer"],
            "scripture": q.get("scripture", []),
            "section": q.get("section", ""),
        }]

    raise ValueError("Catechism data has neither 'lords_days' nor 'questions' key.")