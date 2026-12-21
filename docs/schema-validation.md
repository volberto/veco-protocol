# Schema and example validation

The JSON Schema documents use JSON Schema Draft 2020-12. The common envelope is defined in `schemas/v1/envelope.schema.json`; payload schemas define the structure for availability, capabilities, commands, command results, events and device state.

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

GitHub Actions runs the same test suite on pushes and pull requests targeting `main`.

## Validation scope

The tests currently verify that:
- every schema is valid Draft 2020-12 JSON Schema;
- every example is valid JSON;
- the envelope and corresponding payload schema accept each published example.

This is structural validation only. It does not yet test MQTT broker ACLs, command idempotency, enrollment, authorization or cross-language interoperability. Those require integration tests in the Core and agent repositories.
