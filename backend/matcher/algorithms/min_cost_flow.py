"""
Min-cost max-flow matching.

Owner: Savannah (Optimization and Analysis) - TO BE IMPLEMENTED.

Contract (keep this signature so the API and compare endpoint work):

    def min_cost_flow(instance: MatchingInstance, trace: bool = False) -> MatchResult

What you get from `instance` (see matcher/cost.py):
    instance.patients            list[Patient], in arrival order
    instance.providers           list[Provider]  (.capacity = slots)
    instance.edges[pid][did]     Edge(cost, miles) for every ELIGIBLE pair only

What to return (see matcher/models.py):
    MatchResult(
        algorithm="min_cost_flow",
        assignments=[Assignment(patient_id, provider_id, edge.cost, edge.miles), ...],
        unmatched=[patient ids with no provider],
        runtime_ms=...,
        trace=[...]  # optional step log, e.g. one entry per augmenting path
    )

Suggested graph: source -> each patient (cap 1, cost 0)
                 patient -> eligible provider (cap 1, cost = edge.cost)
                 provider -> sink (cap = capacity, cost 0)
Successive shortest paths with Bellman-Ford (or Dijkstra + potentials).

Until this is written, the API reports min_cost_flow as "not implemented"
and the other algorithms still run.
"""

from __future__ import annotations

from ..cost import MatchingInstance
from ..models import MatchResult


def min_cost_flow(instance: MatchingInstance, trace: bool = False) -> MatchResult:
    raise NotImplementedError("min_cost_flow is Savannah's - not implemented yet")
