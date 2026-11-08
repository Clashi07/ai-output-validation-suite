import json
from pathlib import Path

import pytest

from validators.schema_validator import load_schema

DATA = Path(__file__).resolve().parent.parent / "data"
CONFIGS = Path(__file__).resolve().parent.parent / "configs"


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def output_schema():
    return load_schema("ai_output.schema.json")


@pytest.fixture(scope="session")
def normal_outputs():
    return _load("ai_outputs_normal.json")


@pytest.fixture(scope="session")
def edge_outputs():
    return _load("ai_outputs_edge.json")


@pytest.fixture(scope="session")
def hallucinations():
    return _load("hallucinations.json")


@pytest.fixture
def staging_config():
    return json.loads((CONFIGS / "customer_acme_staging.json").read_text(encoding="utf-8"))


def failure_cases():
    return _load("ai_outputs_failure.json")
