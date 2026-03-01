"""
catechisms/loader.py — Load the correct catechism for a given year and retrieve Q&As.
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
    Each dict has keys: 'number', 'question', 'answer'.
    """
    for ld in catechism_data["lords_days"]:
        if ld["number"] == lords_day_num:
            return ld["questions"]
    raise ValueError(f"Lord's Day {lords_day_num} not found in catechism data.")
