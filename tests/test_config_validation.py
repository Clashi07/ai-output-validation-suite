import copy

import pytest

from validators.config_validator import validate_customer_config

pytestmark = pytest.mark.unit


def test_valid_staging_config_passes(staging_config):
    assert validate_customer_config(staging_config) == []


def test_missing_field_mapping_is_reported(staging_config):
    del staging_config["field_mappings"]["currency"]
    errors = validate_customer_config(staging_config)
    assert any("missing required mapping" in e and "currency" in e for e in errors)


def test_unknown_environment_rejected(staging_config):
    staging_config["environment"] = "qa"
    assert validate_customer_config(staging_config)


def test_prod_requires_high_confidence_threshold(staging_config):
    prod = copy.deepcopy(staging_config)
    prod["environment"] = "prod"
    errors = validate_customer_config(prod)
    assert any("prod requires >= 0.8" in e for e in errors)
    prod["thresholds"]["min_confidence"] = 0.85
    assert validate_customer_config(prod) == []


def test_empty_mappings_rejected(staging_config):
    staging_config["field_mappings"] = {}
    assert validate_customer_config(staging_config)
