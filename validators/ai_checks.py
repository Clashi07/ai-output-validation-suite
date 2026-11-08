"""Checks for AI model outputs: groundedness, consistency, tolerance."""
import re
from statistics import mean

_WORD = re.compile(r"[a-z0-9]+")


def _tokens(text):
    """Lowercase word tokens; thousands separators are removed so 8,400 == 8400."""
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text.lower())
    return set(_WORD.findall(text))


def groundedness(answer, source_text):
    """Share of answer tokens found in the source (1.0 = fully grounded)."""
    answer_tokens = _tokens(answer)
    if not answer_tokens:
        return 0.0
    return len(answer_tokens & _tokens(source_text)) / len(answer_tokens)


def is_grounded(answer, source_text, threshold=0.6):
    return groundedness(answer, source_text) >= threshold


def field_in_source(value, source_text):
    """A numeric/string field value must literally appear in the source."""
    text = f"{value:g}" if isinstance(value, (int, float)) else str(value)
    return text in source_text.replace(",", "")


def consistent_runs(values, tolerance=0.0):
    """Repeated runs of the same prompt: numbers within tolerance, strings equal."""
    if not values:
        raise ValueError("values must not be empty")
    if all(isinstance(v, (int, float)) for v in values):
        return max(values) - min(values) <= tolerance
    return len(set(values)) == 1


def mean_confidence(outputs):
    if not outputs:
        raise ValueError("outputs must not be empty")
    return mean(o["confidence"] for o in outputs)
