import json
from functools import lru_cache
from pathlib import Path

from app.schemas import Scheme

DATA = Path(__file__).resolve().parents[1] / "data"


def load_json(name: str):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


@lru_cache
def catalog() -> dict[str, Scheme]:
    schemes = [Scheme.model_validate(item) for item in load_json("schemes")]
    if len({scheme.id for scheme in schemes}) != len(schemes):
        raise ValueError("Duplicate scheme ID")
    categories = load_json("categories")
    states = load_json("states")
    for scheme in schemes:
        if any(key not in categories for key in scheme.categories):
            raise ValueError(f"Invalid category on {scheme.id}")
        if scheme.state and scheme.state not in states:
            raise ValueError(f"Unknown state on {scheme.id}")
    return {scheme.id: scheme for scheme in schemes}
