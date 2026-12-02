"""
Greedy baseline: first come, first served.

Problem
    Input:  patients (in arrival order), providers with capacities,
            and the cost of every eligible patient-provider pair.
    Output: each patient assigned to at most one provider, no provider
            over capacity, only eligible pairs used.

Design
    Walk through patients in arrival order. Each one takes the cheapest
    eligible provider that still has an open slot. Nobody is ever moved
    once placed.

    This mimics how clinics often work in practice (whoever calls first
    gets the slot), so it is the baseline the smarter algorithms are
    measured against. It is fast but can be unstable: an urgent patient
    who arrives late can be pushed to an expensive provider while a
    routine patient holds the cheap slot.

Time complexity
    O(P * D): each of P patients scans at most D eligible providers.
    (Building the cost table beforehand is also O(P * D).)
    Space: O(D) for remaining capacities.

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

import time

from ..cost import MatchingInstance
from ..models import Assignment, MatchResult
from ..preferences import patient_key


def greedy_match(instance: MatchingInstance, trace: bool = False) -> MatchResult:
    start = time.perf_counter()

    remaining = {d.id: d.capacity for d in instance.providers}
    assignments: list[Assignment] = []
    unmatched: list[str] = []
    log: list[dict] = []

    for patient in instance.patients:  # arrival order
        best = None
        best_key = None
        for provider_id in instance.edges[patient.id]:
            if remaining[provider_id] <= 0:
                continue
            key = patient_key(instance, patient.id, provider_id)
            if best_key is None or key < best_key:
                best, best_key = provider_id, key

        if best is None:
            unmatched.append(patient.id)
            if trace:
                log.append({"step": len(log) + 1, "patient": patient.id, "action": "unmatched",
                            "reason": "no eligible provider with an open slot"})
            continue

        remaining[best] -= 1
        edge = instance.edges[patient.id][best]
        assignments.append(Assignment(patient.id, best, edge.cost, edge.miles))
        if trace:
            log.append({"step": len(log) + 1, "patient": patient.id, "action": "assigned",
                        "provider": best, "cost": round(edge.cost, 2),
                        "slots_left": remaining[best]})

    runtime_ms = (time.perf_counter() - start) * 1000
    return MatchResult("greedy", assignments, unmatched, runtime_ms, log)
