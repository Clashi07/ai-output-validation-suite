import pytest

from validators.ai_checks import (consistent_runs, field_in_source, groundedness,
                                  is_grounded, mean_confidence)

pytestmark = pytest.mark.unit


def test_grounded_answers_pass(normal_outputs):
    for item in normal_outputs:
        assert is_grounded(item["answer"], item["source_text"]), item["id"]


def test_hallucinated_answer_is_flagged(hallucinations):
    item = hallucinations[0]
    assert not is_grounded(item["answer"], item["source_text"])


def test_wrong_total_not_found_in_source(hallucinations):
    item = hallucinations[1]
    assert not field_in_source(item["fields"]["total"], item["source_text"])


def test_correct_fields_found_in_source(normal_outputs):
    for item in normal_outputs:
        assert field_in_source(item["fields"]["total"], item["source_text"]), item["id"]


def test_thousands_separator_does_not_break_groundedness():
    assert groundedness("8400", "Amount payable 8,400") == 1.0


def test_empty_answer_has_zero_groundedness():
    assert groundedness("", "anything") == 0.0


@pytest.mark.parametrize(
    "values, tolerance, expected",
    [
        ([100.0, 100.0, 100.0], 0, True),
        ([100.0, 100.2, 99.8], 0.5, True),
        ([100.0, 101.0], 0.5, False),
        (["USD", "USD", "USD"], 0, True),
        (["USD", "EUR"], 0, False),
    ],
)
def test_consistency_across_repeated_runs(values, tolerance, expected):
    assert consistent_runs(values, tolerance) is expected


def test_consistency_rejects_empty_input():
    with pytest.raises(ValueError):
        consistent_runs([])


def test_mean_confidence(normal_outputs):
    assert mean_confidence(normal_outputs) == pytest.approx(0.9166, abs=1e-3)


def test_mean_confidence_rejects_empty():
    with pytest.raises(ValueError):
        mean_confidence([])
