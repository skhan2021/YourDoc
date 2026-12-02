"""
Summary numbers for one algorithm's result, used by the compare endpoint
and the comparison table in the UI.

Savannah's benchmark script can reuse summarize() instead of
recomputing these.

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

from .cost import MatchingInstance
from .models import MatchResult
from .stability import find_blocking_pairs


def summarize(instance: MatchingInstance, result: MatchResult) -> dict:
    """O(P * D), dominated by the blocking-pair check."""
    n = len(instance.patients)
    matched = len(result.assignments)
    costs = [a.cost for a in result.assignments]
    miles = [a.distance_mi for a in result.assignments]

    urgent_ids = {p.id for p in instance.patients if p.urgency >= 3}
    urgent_matched = sum(1 for a in result.assignments if a.patient in urgent_ids)

    return {
        "patients": n,
        "matched": matched,
        "unmatched": len(result.unmatched),
        "match_rate": round(matched / n, 4) if n else 0.0,
        "total_cost": round(sum(costs), 2),
        "avg_cost": round(sum(costs) / matched, 2) if matched else 0.0,
        "avg_distance_mi": round(sum(miles) / matched, 2) if matched else 0.0,
        "max_distance_mi": round(max(miles), 2) if miles else 0.0,
        "max_cost": round(max(costs), 2) if costs else 0.0,
        "urgent_match_rate": round(urgent_matched / len(urgent_ids), 4) if urgent_ids else None,
        "blocking_pairs": len(find_blocking_pairs(instance, result)),
        "runtime_ms": round(result.runtime_ms, 3),
    }
