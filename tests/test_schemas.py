import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas" / "v1"
EXAMPLES_DIR = ROOT / "examples"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_all_schemas_are_valid_json_schema():
    for path in SCHEMA_DIR.glob("*.schema.json"):
        schema = load_json(path)
        Draft202012Validator.check_schema(schema)


def test_examples_match_envelope_schema():
    schema = load_json(SCHEMA_DIR / "envelope.schema.json")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    examples = list(EXAMPLES_DIR.glob("*.json"))
    assert examples, "At least one protocol example is required"
    for path in examples:
        validator.validate(load_json(path))


def test_payload_examples_match_type_schema():
    mapping = {
        "command-media-play.json": "command.schema.json",
        "availability-online.json": "availability.schema.json",
    }
    for example_name, schema_name in mapping.items():
        Draft202012Validator(
            load_json(SCHEMA_DIR / schema_name),
            format_checker=FormatChecker(),
        ).validate(load_json(EXAMPLES_DIR / example_name)["payload"])
