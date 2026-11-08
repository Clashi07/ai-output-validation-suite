import pytest

from tests.conftest import failure_cases
from validators.schema_validator import validate

pytestmark = pytest.mark.unit


def test_normal_outputs_are_valid(normal_outputs, output_schema):
    for item in normal_outputs:
        assert validate(item, output_schema) == [], item["id"]


def test_edge_outputs_are_valid(edge_outputs, output_schema):
    for item in edge_outputs:
        assert validate(item, output_schema) == [], item["id"]


@pytest.mark.parametrize("case", failure_cases(), ids=lambda c: c["case"])
def test_failure_cases_are_rejected_with_clear_message(case, output_schema):
    errors = validate(case["output"], output_schema)
    assert errors, f"{case['case']} should have been rejected"
    assert any(case["expected_error"] in e for e in errors), errors


@pytest.mark.parametrize("confidence", [-0.01, 1.01, 2, -1])
def test_confidence_boundaries_just_outside_range_fail(normal_outputs, output_schema, confidence):
    item = {**normal_outputs[0], "confidence": confidence}
    assert validate(item, output_schema)


@pytest.mark.parametrize("confidence", [0, 0.5, 1])
def test_confidence_boundaries_inside_range_pass(normal_outputs, output_schema, confidence):
    item = {**normal_outputs[0], "confidence": confidence}
    assert validate(item, output_schema) == []
