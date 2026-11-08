"""Validate customer configurations before they reach a pipeline."""
from validators.schema_validator import load_schema, validate

REQUIRED_TARGET_FIELDS = {"invoice_number", "total", "currency"}


def validate_customer_config(config):
    errors = validate(config, load_schema("customer_config.schema.json"))
    mapped = set(config.get("field_mappings", {}))
    missing = REQUIRED_TARGET_FIELDS - mapped
    if missing:
        errors.append(f"field_mappings: missing required mapping(s) {sorted(missing)}")
    if config.get("environment") == "prod" and config.get("thresholds", {}).get("min_confidence", 1) < 0.8:
        errors.append("thresholds/min_confidence: prod requires >= 0.8")
    return errors
