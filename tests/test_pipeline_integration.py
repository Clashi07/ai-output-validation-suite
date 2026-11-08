"""Integration: run the full validation pipeline over every dataset."""
import pytest

from validators.ai_checks import field_in_source, is_grounded, mean_confidence
from validators.config_validator import validate_customer_config
from validators.schema_validator import validate

pytestmark = pytest.mark.integration


def run_pipeline(outputs, schema, min_confidence):
    """Return (passed, rejected) where rejected items carry the reasons."""
    passed, rejected = [], []
    for item in outputs:
        reasons = validate(item, schema)
        if not reasons:
            if item["confidence"] < min_confidence:
                reasons.append("confidence below customer threshold")
            if not is_grounded(item["answer"], item["source_text"]):
                reasons.append("answer not grounded in source")
            if not field_in_source(item["fields"]["total"], item["source_text"]):
                reasons.append("total not found in source")
        (rejected if reasons else passed).append({"id": item.get("id"), "reasons": reasons} if reasons else item)
    return passed, rejected


def test_config_then_pipeline_accepts_clean_data(staging_config, normal_outputs, output_schema):
    assert validate_customer_config(staging_config) == []
    passed, rejected = run_pipeline(normal_outputs, output_schema, staging_config["thresholds"]["min_confidence"])
    assert len(passed) == len(normal_outputs)
    assert rejected == []
    assert mean_confidence(passed) > staging_config["thresholds"]["min_confidence"]


def test_pipeline_rejects_hallucinated_outputs(staging_config, hallucinations, output_schema):
    candidates = [{**h, "confidence": 0.95} for h in hallucinations]
    passed, rejected = run_pipeline(candidates, output_schema, staging_config["thresholds"]["min_confidence"])
    assert passed == []
    assert {r["id"] for r in rejected} == {"hall-001", "hall-002"}


def test_pipeline_applies_customer_confidence_threshold(staging_config, edge_outputs, output_schema):
    passed, rejected = run_pipeline(edge_outputs, output_schema, staging_config["thresholds"]["min_confidence"])
    assert [p["id"] for p in passed] == ["edge-max-confidence"]
    assert rejected[0]["id"] == "edge-zero-total"
    assert "confidence below customer threshold" in rejected[0]["reasons"]
