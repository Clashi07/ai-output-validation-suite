# AI Output Validation Suite

A small PyTest project that validates AI/LLM extraction outputs and customer pipeline configurations, with unit and integration tests wired into GitHub Actions.

## What it tests
- **JSON schema validation** of AI outputs (required fields, types, enums, patterns, confidence range 0-1, unknown fields rejected)
- **AI output quality checks**: groundedness (hallucination detection against the source text), field-in-source verification, consistency across repeated runs with tolerance
- **Customer configuration validation**: field mappings, environment rules (e.g. prod needs `min_confidence >= 0.8`)
- **Test data coverage**: `data/` holds normal, edge, failure and hallucination datasets
- **Integration pipeline**: config check, schema check, confidence threshold, groundedness, field verification, on every dataset

## Run it
```bash
pip install -r requirements.txt
pytest                      # everything
pytest -m unit              # fast unit tests
pytest -m integration       # full pipeline tests
pytest --cov=validators --cov-report=term-missing
```

## CI
`.github/workflows/ci.yml` runs unit and integration tests on Python 3.11 and 3.12 for each push and pull request, reports coverage, and uploads a JUnit XML report as an artifact.

## Structure
```
validators/   schema_validator.py, ai_checks.py, config_validator.py
schemas/      ai_output.schema.json, customer_config.schema.json
data/         normal / edge / failure / hallucination datasets
configs/      sample customer configuration
tests/        unit + integration tests (parametrized)
```

## A bug the tests caught
The first groundedness check treated `8,400` in the source and `8400` in the answer as different tokens, so a correct answer was flagged as hallucinated. The suite caught it, and tokens now ignore thousands separators (regression test added).
