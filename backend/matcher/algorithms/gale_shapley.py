"""
Stable matching: patient-proposing Gale-Shapley with provider capacities
(the "hospitals / residents" version of the stable marriage problem).

Problem
    Input:  patients, providers with capacities, eligible pairs.
            Each patient ranks eligible providers by cost (cheapest first).
            Each provider ranks patients by urgency, then distance, then
            arrival order (see preferences.py).
    Output: a matching with no provider over capacity and no
            BLOCKING PAIR. A blocking pair is a patient p and provider d
            where p would rather have d than what p got, AND d either has
            a free slot or would rather have p than one of its patients.

Design
    1. Every patient starts free and sorts their eligible providers.
    2. While some free patient still has providers left to try:
         - they "propose" to the next provider on their list;
         - the provider tentatively holds them;
         - if the provider is now over capacity, it rejects the patient
           it likes least, who becomes free again.
    3. Patients who run out of providers stay unmatched.

    Each provider keeps its held patients in a min-heap ordered by how
    much it likes them, so the least-liked patient is always on top
    and can be rejected in O(log C).

    Known result (Roth, 1984): this produces a stable matching, and it is
    patient-optimal: every patient gets the best provider they could
    get in ANY stable matching.

Time complexity
    Sorting preference lists: O(P * D log D).
    Proposals: each patient proposes to each provider at most once, so at
    most P * D proposals, each costing O(log C) for the heap
    (C = largest capacity).
    Total: O(P * D * (log D + log C)). Space: O(P * D) for the lists.

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

import heapq
import time
from collections import deque

from ..cost import MatchingInstance
from ..models import Assignment, MatchResult
from ..preferences import patient_preference_list, provider_key


def gale_shapley(instance: MatchingInstance, trace: bool = False) -> MatchResult:
    start = time.perf_counter()

    prefs = {p.id: patient_preference_list(instance, p.id) for p in instance.patients}
    next_choice = {p.id: 0 for p in instance.patients}       # index of next provider to try
    capacity = {d.id: d.capacity for d in instance.providers}
    held: dict[str, list[tuple]] = {d.id: [] for d in instance.providers}  # min-heap per provider

    free = deque(p.id for p in instance.patients)  # arrival order
    unmatched: list[str] = []
    log: list[dict] = []

    def note(event: dict) -> None:
        if trace:
            event["step"] = len(log) + 1
            log.append(event)

    while free:
        patient_id = free.popleft()

        if next_choice[patient_id] >= len(prefs[patient_id]):
            unmatched.append(patient_id)
            note({"patient": patient_id, "action": "gives up", "reason": "no providers left to try"})
            continue

        provider_id = prefs[patient_id][next_choice[patient_id]]
        next_choice[patient_id] += 1

        heap = held[provider_id]
        heapq.heappush(heap, (provider_key(instance, provider_id, patient_id), patient_id))

        if len(heap) <= capacity[provider_id]:
            note({"patient": patient_id, "action": "proposes", "provider": provider_id,
                  "result": "held", "slots_used": f"{len(heap)}/{capacity[provider_id]}"})
            continue

        # Over capacity: drop the patient this provider likes least.
        _, rejected = heapq.heappop(heap)
        free.append(rejected)
        if rejected == patient_id:
            note({"patient": patient_id, "action": "proposes", "provider": provider_id,
                  "result": "rejected", "reason": "provider is full with patients it prefers"})
        else:
            note({"patient": patient_id, "action": "proposes", "provider": provider_id,
                  "result": "held", "bumped": rejected,
                  "reason": f"provider prefers {patient_id} over {rejected}"})

    assignments: list[Assignment] = []
    for provider_id, heap in held.items():
        for _, patient_id in heap:
            edge = instance.edges[patient_id][provider_id]
            assignments.append(Assignment(patient_id, provider_id, edge.cost, edge.miles))

    # Report in arrival order so results are easy to read and compare.
    assignments.sort(key=lambda a: instance.arrival[a.patient])
    unmatched.sort(key=lambda pid: instance.arrival[pid])

    runtime_ms = (time.perf_counter() - start) * 1000
    return MatchResult("gale_shapley", assignments, unmatched, runtime_ms, log)
