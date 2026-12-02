"""Shared test setup: make the backend importable and load the toy dataset."""

import json
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from data.generator import generate  # noqa: E402
from matcher import MatchingInstance, parse_instance  # noqa: E402


def load_sample() -> dict:
    with (BACKEND / "data" / "sample_small.json").open() as f:
        return json.load(f)


def instance_from(data: dict, params=None) -> MatchingInstance:
    patients, providers = parse_instance(data)
    return MatchingInstance(patients, providers, params)


def random_instance(num_patients: int, num_providers: int, seed: int) -> MatchingInstance:
    return instance_from(generate(num_patients, num_providers, seed))


@pytest.fixture
def sample():
    return instance_from(load_sample())
