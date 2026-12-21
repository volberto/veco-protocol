import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas" / "v1"
EXAMPLES = ROOT / "examples"


def load_json(path: Path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def validate(instance, schema_path: Path):
    schema = load_json(schema_path)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.path))
    assert not errors, "\n".join(error.message for error in errors)


def test_all_schema_documents_are_valid_json_schema():
    for path in SCHEMAS.glob("*.schema.json"):
        Draft202012Validator.check_schema(load_json(path))


def test_all_examples_are_valid_json():
    for path in EXAMPLES.glob("*.json"):
        load_json(path)


def test_availability_example():
    message = load_json(EXAMPLES / "availability-online.json")
    validate(message, SCHEMAS / "envelope.schema.json")
    assert message["type"] == "availability"
    validate(message["payload"], SCHEMAS / "availability.schema.json")


def test_capabilities_example():
    message = load_json(EXAMPLES / "capabilities.json")
    validate(message, SCHEMAS / "envelope.schema.json")
    assert message["type"] == "capabilities"
    validate(message["payload"], SCHEMAS / "capabilities.schema.json")


def test_command_example():
    message = load_json(EXAMPLES / "command-play.json")
    validate(message, SCHEMAS / "envelope.schema.json")
    assert message["type"] == "command"
    validate(message["payload"], SCHEMAS / "command.schema.json")


def test_command_result_example():
    message = load_json(EXAMPLES / "command-result.json")
    validate(message, SCHEMAS / "envelope.schema.json")
    assert message["type"] == "command_result"
    validate(message["payload"], SCHEMAS / "command-result.schema.json")
