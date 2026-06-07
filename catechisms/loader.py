"""
catechisms/loader.py — Load the correct catechism for a given year and retrieve Q&As.

Supports two catechism formats:
  - "lords_days" format (Heidelberg): {"name": ..., "lords_days": [{"number": N, "questions": [...]}]}
  - "questions" format (Westminster Kids): {"name": ..., "questions": [{"number": N, ...}]}
    Rotation: one question per Lord's Day, cycling through all questions.
"""

import json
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


def get_lords_day_content(catechism_data: dict, lords_day_num: int) -> list[dict]:
    """
    Return the list of Q&A dicts for the given Lord's Day number.
    Each dict has keys: 'number', 'question', 'answer', and optionally 'scripture'.

    Supports two formats:
      - Heidelberg "lords_days": looks up by lords_day_num directly (1–52).
      - Westminster Kids "questions": rotates through 138 questions using lords_day_num
        as a 1-based index, wrapping around modulo total questions.
    """
    # --- Heidelberg / lords_days format ---
    if "lords_days" in catechism_data:
        for ld in catechism_data["lords_days"]:
            if ld["number"] == lords_day_num:
                return ld["questions"]
        raise ValueError(f"Lord's Day {lords_day_num} not found in catechism data.")

    # --- Westminster Kids / flat questions format ---
    if "questions" in catechism_data:
        all_questions = catechism_data["questions"]
        total = len(all_questions)
        # lords_day_num is 1-indexed; rotate through all questions
        idx = (lords_day_num - 1) % total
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