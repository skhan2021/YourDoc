"""
Gale-Shapley tests. The brute-force test is the "verification through
code execution" for report section 5: on small random cases it lists
EVERY valid matching, keeps the stable ones, and checks that
Gale-Shapley's answer is stable and at least as good for every patient
as any other stable matching (patient-optimal).
"""

from itertools import product

import pytest

from matcher import MatchingInstance, MatchResult, Patient, Provider
from matcher.algorithms import gale_shapley
from matcher.models import Assignment
from matcher.preferences import patient_key
from matcher.stability import find_blocking_pairs, validate_matching

from conftest import generate, instance_from, random_instance


def test_toy_example_matches_hand_trace(sample):
    result = gale_shapley(sample)
    assert result.provider_of() == {"P1": "D2", "P2": "D1", "P3": "D3", "P4": "D2"}
    assert result.unmatched == ["P5"]
    assert find_blocking_pairs(sample, result) == []


def test_urgent_patient_bumps_routine_patient(sample):
    trace = gale_shapley(sample, trace=True).trace
    bump = next(step for step in trace if step.get("bumped"))
    assert (bump["patient"], bump["provider"], bump["bumped"]) == ("P2", "D1", "P1")


@pytest.mark.parametrize("seed", range(40))
def test_valid_and_stable_on_random_data(seed):
    inst = random_instance(80, 10, seed)
    result = gale_shapley(inst)
    assert validate_matching(inst, result) == []
    assert find_blocking_pairs(inst, result) == []


def test_no_providers_means_everyone_unmatched(sample):
    inst = MatchingInstance(sample.patients, [])
    result = gale_shapley(inst)
    assert result.assignments == []
    assert result.unmatched == [p.id for p in sample.patients]


def test_zero_capacity_provider_is_never_used():
    patients = [Patient("P1", 40, -75, "medicaid", "english", 3)]
    providers = [Provider("D1", 40, -75, ["medicaid"], ["english"], 0, {"medicaid": 0}),
                 Provider("D2", 41, -75, ["medicaid"], ["english"], 1, {"medicaid": 50})]
    result = gale_shapley(MatchingInstance(patients, providers))
    assert result.provider_of() == {"P1": "D2"}


# ---------- brute force (small inputs only: exponential) ----------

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


def rank(inst, patient_id, provider_id):
    """Comparable value: lower = better for the patient; unmatched = worst."""
    return (1, ()) if provider_id is None else (0, patient_key(inst, patient_id, provider_id))


def tight_instance(seed: int) -> MatchingInstance:
    """6 patients, 3 providers with only 1-2 slots each, so patients
    compete for slots (the interesting case for stability)."""
    data = generate(6, 3, seed)
    for j, provider in enumerate(data["providers"]):
        provider["capacity"] = 1 + (seed + j) % 2
    return instance_from(data)


@pytest.mark.parametrize("seed", range(60))
def test_matches_brute_force_on_tiny_inputs(seed):
    inst = tight_instance(seed)
    gs = gale_shapley(inst).provider_of()

    stable = [combo for combo in all_valid_matchings(inst)
              if not find_blocking_pairs(inst, as_result(inst, combo))]
    assert stable, "a stable matching always exists"

    gs_combo = tuple(gs.get(p.id) for p in inst.patients)
    assert gs_combo in stable

    for combo in stable:
        for patient, other in zip(inst.patients, combo):
            assert rank(inst, patient.id, gs.get(patient.id)) <= rank(inst, patient.id, other)
