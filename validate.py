"""
JSON Validator — validates a JSON file against a hardcoded Pydantic model.

Usage:
    python validate.py <path_to_json_file>

Customise the model class below to match your schema, then re-run.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, EmailStr, ValidationError


# ---------------------------------------------------------------------------
# Model definition – edit this section to match your JSON structure
# ---------------------------------------------------------------------------

class User(BaseModel):
    """Example model.  Replace with your own fields."""

    name: str
    email: EmailStr
    age: int
    active: bool = True
    nickname: Optional[str] = None


# Point this to the model class you want to validate against
MODEL = User

# ---------------------------------------------------------------------------
# CLI & validation logic
# ---------------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a JSON file against a Pydantic model.",
    )
    parser.add_argument(
        "json_file",
        type=Path,
        help="Path to the JSON file to validate.",
    )
    return parser.parse_args()


def load_json(path: Path) -> dict:
    """Read and parse a JSON file, exiting on common errors."""
    if not path.exists():
        print(f"Error: file not found — {path}")
        sys.exit(1)

    try:
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON — {exc.msg} (line {exc.lineno}, col {exc.colno})")
        sys.exit(1)

    if not isinstance(data, dict):
        print(f"Error: expected a JSON object at the top level, got {type(data).__name__}")
        sys.exit(1)

    return data


def validate(data: dict) -> None:
    """Validate *data* against MODEL. Print results and set exit code."""
    try:
        instance = MODEL.model_validate(data)
    except ValidationError as exc:
        print(f"Validation FAILED — {exc.error_count()} error(s):\n")
        for err in exc.errors():
            loc = " → ".join(str(part) for part in err["loc"]) or "(root)"
            print(f"  Field : {loc}")
            print(f"  Type  : {err['type']}")
            print(f"  Detail: {err['msg']}")
            print()
        sys.exit(1)

    print("Validation successful ✓")
    print(f"Parsed object: {instance.model_dump()}")


def main() -> None:
    args = parse_args()
    data = load_json(args.json_file)
    validate(data)


if __name__ == "__main__":
    main()
