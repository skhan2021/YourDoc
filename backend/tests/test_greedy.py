import pytest

from matcher.algorithms import greedy_match
from matcher.stability import validate_matching

from conftest import random_instance


def test_toy_example_matches_hand_trace(sample):
    """Section 5 toy example: arrival order decides who gets the cheap clinic."""
    result = greedy_match(sample)
    assert result.provider_of() == {"P1": "D1", "P2": "D3", "P3": "D2", "P4": "D2"}
    assert result.unmatched == ["P5"]


def test_first_arrival_gets_contested_slot(sample):
    # P1 (routine) arrives before P2 (urgent); both want D1, which has one slot.
    assert greedy_match(sample).provider_of()["P1"] == "D1"


def test_trace_has_one_step_per_patient(sample):
    result = greedy_match(sample, trace=True)
    assert len(result.trace) == len(sample.patients)


@pytest.mark.parametrize("seed", range(30))
def test_always_valid_on_random_data(seed):
    inst = random_instance(60, 8, seed)
    assert validate_matching(inst, greedy_match(inst)) == []
