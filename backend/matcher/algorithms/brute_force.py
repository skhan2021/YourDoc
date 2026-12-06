"""Exhaustive solver for tiny inputs, used only to verify min_cost_flow.

Tries every option for every patient (each eligible provider, or unmatched).
Best = most patients matched, then lowest total cost.
Runtime is O((providers + 1) ** patients), so keep patients <= 8 or so.
"""

from ..cost import MatchingInstance


def brute_force(instance: MatchingInstance) -> tuple[int, float]:
    #eturn (number_matched, total_cost)
    patients = instance.patients
    remaining = {d.id: d.capacity for d in instance.providers}
    best = (0, 0.0)

    def search(i: int, matched: int, total: float) -> None:
        nonlocal best
        if i == len(patients):
            if matched > best[0] or (matched == best[0] and total < best[1]):
                best = (matched, total)
            return
        for provider_id, edge in instance.edges[patients[i].id].items():
            if remaining[provider_id] > 0:
                remaining[provider_id] -= 1
                search(i + 1, matched + 1, total + edge.cost)
                remaining[provider_id] += 1
        search(i + 1, matched, total)  #leave this patient unmatched

    search(0, 0, 0.0)
    return best