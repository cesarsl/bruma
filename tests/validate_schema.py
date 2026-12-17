"""Check the palette against its local JSON Schema in CI."""
import json
from pathlib import Path

import jsonschema

root = Path(__file__).resolve().parents[1]
jsonschema.validate(
    json.loads((root / "palette.json").read_bytes()),
    json.loads((root / "palette.schema.json").read_bytes()),
)
