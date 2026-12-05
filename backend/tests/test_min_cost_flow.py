"""
Min-cost max-flow tests. The brute-force test checks optimality: on
small random cases it lists every valid matching and confirms min-cost
flow matches the most patients possible at the lowest possible cost.
"""

import pytest

from matcher import MatchingInstance
from matcher.algorithms import gale_shapley, greedy_match, min_cost_flow
from matcher.stability import validate_matching

from conftest import all_valid_matchings, random_instance, tight_instance


def total(inst, combo):
    return sum(inst.edges[p.id][d].cost for p, d in zip(inst.patients, combo) if d is not None)


def test_toy_example(sample):
    result = min_cost_flow(sample)
    assert result.provider_of() == {"P1": "D2", "P2": "D1", "P3": "D2", "P5": "D3"}
    assert result.unmatched == ["P4"]
    assert sum(a.cost for a in result.assignments) == pytest.approx(91.70, abs=0.01)


def test_toy_trace_shows_patients_being_moved(sample):
    trace = min_cost_flow(sample, trace=True).trace
    assert [step["path"] for step in trace] == [
        "P2 -> D1",
        "P1 -> D3",
        "P3 -> D3 -> P1 -> D2",   # P3 takes D3; P1 moves to D2
        "P5 -> D3 -> P3 -> D2",   # P5 takes D3; P3 moves to D2
    ]
    assert sum(step["path_cost"] for step in trace) == pytest.approx(91.70, abs=0.01)


@pytest.mark.parametrize("seed", range(30))
def test_valid_on_random_data(seed):
    inst = random_instance(60, 8, seed)
    assert validate_matching(inst, min_cost_flow(inst)) == []


@pytest.mark.parametrize("seed", range(20))
def test_never_worse_than_the_other_algorithms(seed):
    """Max flow: matches at least as many patients as greedy or Gale-Shapley.
    Min cost: when it matches the same number, it is no more expensive."""
    inst = random_instance(40, 6, seed)
    flow = min_cost_flow(inst)
    flow_cost = sum(a.cost for a in flow.assignments)
    for other in (greedy_match(inst), gale_shapley(inst)):
        assert len(flow.assignments) >= len(other.assignments)
        if len(flow.assignments) == len(other.assignments):
            assert flow_cost <= sum(a.cost for a in other.assignments) + 1e-6


def test_no_providers_means_everyone_unmatched(sample):
    result = min_cost_flow(MatchingInstance(sample.patients, []))
    assert result.assignments == [] and len(result.unmatched) == len(sample.patients)


@pytest.mark.parametrize("seed", range(60))
def test_matches_brute_force_on_tiny_inputs(seed):
    inst = tight_instance(seed)
    flow = min_cost_flow(inst).provider_of()
    flow_combo = tuple(flow.get(p.id) for p in inst.patients)

    best_size = max(sum(d is not None for d in combo) for combo in all_valid_matchings(inst))
    best_cost = min(total(inst, combo) for combo in all_valid_matchings(inst)
                    if sum(d is not None for d in combo) == best_size)

    assert len(flow) == best_size
    assert total(inst, flow_combo) == pytest.approx(best_cost, abs=1e-6)
