from matcher import MatchResult
from matcher.algorithms import greedy_match
from matcher.models import Assignment
from matcher.stability import find_blocking_pairs, validate_matching


def test_greedy_toy_result_has_blocking_pair(sample):
    """P2 (urgent) would rather have D1, and D1 would rather have P2 than P1."""
    pairs = {(b["patient"], b["provider"]) for b in find_blocking_pairs(sample, greedy_match(sample))}
    assert ("P2", "D1") in pairs


def test_detects_provider_over_capacity(sample):
    bad = MatchResult("manual", [Assignment("P1", "D1", 0, 0), Assignment("P2", "D1", 0, 0)],
                      ["P3", "P4", "P5"])
    assert any("capacity" in p for p in validate_matching(sample, bad))


def test_detects_ineligible_pair(sample):
    # P3 has Medicare; D1 does not take it.
    bad = MatchResult("manual", [Assignment("P3", "D1", 0, 0)], ["P1", "P2", "P4", "P5"])
    assert any("not an eligible pair" in p for p in validate_matching(sample, bad))


def test_detects_missing_patient(sample):
    bad = MatchResult("manual", [], ["P1", "P2"])
    assert any("missing" in p for p in validate_matching(sample, bad))


def test_empty_matching_with_free_slots_is_unstable(sample):
    empty = MatchResult("manual", [], [p.id for p in sample.patients])
    assert len(find_blocking_pairs(sample, empty)) > 0
