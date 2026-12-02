"""
Checks run on ANY algorithm's result:

- validate_matching: the result follows the rules (eligible pairs only,
  nobody matched twice, no provider over capacity).
- find_blocking_pairs: lists every (patient, provider) pair that would
  both rather be matched to each other. Zero blocking pairs = stable.

Used by the tests, by the compare endpoint, and in the report to show
that greedy and min-cost flow can be unstable while Gale-Shapley never is.

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

from collections import Counter

from .cost import MatchingInstance
from .models import MatchResult
from .preferences import patient_prefers, provider_key


def validate_matching(instance: MatchingInstance, result: MatchResult) -> list[str]:
    """Return a list of rule violations (empty list = valid). O(P + D)."""
    problems: list[str] = []
    seen: set[str] = set()
    load: Counter = Counter()

    for a in result.assignments:
        if a.patient in seen:
            problems.append(f"{a.patient} is matched more than once")
        seen.add(a.patient)
        if a.provider not in instance.edges.get(a.patient, {}):
            problems.append(f"{a.patient} -> {a.provider} is not an eligible pair")
        load[a.provider] += 1

    for provider_id, count in load.items():
        provider = instance.provider_by_id.get(provider_id)
        if provider is None:
            problems.append(f"unknown provider {provider_id}")
        elif count > provider.capacity:
            problems.append(f"{provider_id} has {count} patients but capacity {provider.capacity}")

    for pid in result.unmatched:
        if pid in seen:
            problems.append(f"{pid} is listed as both matched and unmatched")
        seen.add(pid)

    missing = set(instance.patient_by_id) - seen
    for pid in sorted(missing):
        problems.append(f"{pid} is missing from the result")

    return problems


def find_blocking_pairs(instance: MatchingInstance, result: MatchResult) -> list[dict]:
    """Every pair (p, d) where p prefers d to p's current provider and d
    has a free slot or prefers p to its least-liked current patient.

    Time: O(P * D) - each eligible pair is checked once, using each
    provider's precomputed load and least-liked patient.
    """
    current = result.provider_of()

    load: Counter = Counter(current.values())
    least_liked: dict[str, tuple] = {}
    for patient_id, provider_id in current.items():
        key = provider_key(instance, provider_id, patient_id)
        if provider_id not in least_liked or key < least_liked[provider_id][0]:
            least_liked[provider_id] = (key, patient_id)

    blocking: list[dict] = []
    for patient in instance.patients:
        mine = current.get(patient.id)
        for provider_id in instance.edges[patient.id]:
            if provider_id == mine or not patient_prefers(instance, patient.id, provider_id, mine):
                continue
            provider = instance.provider_by_id[provider_id]
            if load[provider_id] < provider.capacity:
                blocking.append({"patient": patient.id, "provider": provider_id,
                                 "reason": "provider has a free slot"})
                continue
            worst_key, worst_patient = least_liked[provider_id]
            if provider_key(instance, provider_id, patient.id) > worst_key:
                blocking.append({"patient": patient.id, "provider": provider_id,
                                 "reason": f"provider prefers {patient.id} over {worst_patient}"})
    return blocking
