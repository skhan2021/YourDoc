"""Shared test setup: make the backend importable and load the toy dataset."""

import json
import sys
from itertools import product
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from data.generator import generate  # noqa: E402
from matcher import MatchingInstance, MatchResult, parse_instance  # noqa: E402
from matcher.models import Assignment  # noqa: E402


def load_sample() -> dict:
    with (BACKEND / "data" / "sample_small.json").open() as f:
        return json.load(f)


def instance_from(data: dict, params=None) -> MatchingInstance:
    patients, providers = parse_instance(data)
    return MatchingInstance(patients, providers, params)


def random_instance(num_patients: int, num_providers: int, seed: int) -> MatchingInstance:
    return instance_from(generate(num_patients, num_providers, seed))


# ---------- brute force helpers (small inputs only: exponential) ----------

def all_valid_matchings(inst: MatchingInstance):
    """Every way to give each patient one eligible provider or nothing,
    without going over capacity. (D + 1)^P combinations."""
    options = [[None] + list(inst.edges[p.id]) for p in inst.patients]
    capacity = {d.id: d.capacity for d in inst.providers}
    for combo in product(*options):
        load = {}
        for d in combo:
            if d is not None:
                load[d] = load.get(d, 0) + 1
        if all(load[d] <= capacity[d] for d in load):
            yield combo


def as_result(inst: MatchingInstance, combo) -> MatchResult:
    assignments, unmatched = [], []
    for patient, d in zip(inst.patients, combo):
        if d is None:
            unmatched.append(patient.id)
        else:
            e = inst.edges[patient.id][d]
            assignments.append(Assignment(patient.id, d, e.cost, e.miles))
    return MatchResult("brute_force", assignments, unmatched)


def tight_instance(seed: int) -> MatchingInstance:
    """6 patients, 3 providers with only 1-2 slots each, so patients
    compete for slots (the interesting case for stability)."""
    data = generate(6, 3, seed)
    for j, provider in enumerate(data["providers"]):
        provider["capacity"] = 1 + (seed + j) % 2
    return instance_from(data)


@pytest.fixture
def sample():
    return instance_from(load_sample())
