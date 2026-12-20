"""Check the palette against its local JSON Schema in CI."""
import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]


def main():
    jsonschema.validate(
        json.loads((ROOT / "palette.json").read_bytes()),
        json.loads((ROOT / "palette.schema.json").read_bytes()),
    )


if __name__ == "__main__":
    main()
