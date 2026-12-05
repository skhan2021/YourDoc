"""
Min-cost max-flow matching (not implemented yet).

Interface used by the API and the compare endpoint:

    def min_cost_flow(instance: MatchingInstance, trace: bool = False) -> MatchResult

Input (see matcher/cost.py):
    instance.patients            list[Patient], in arrival order
    instance.providers           list[Provider] (.capacity = slots)
    instance.edges[pid][did]     Edge(cost, miles) for every eligible pair

Output (see matcher/models.py):
    MatchResult(algorithm="min_cost_flow", assignments=[...], unmatched=[...],
                runtime_ms=..., trace=[...])    # trace is optional

Until it is implemented, the API reports min_cost_flow as "not implemented"
and the other algorithms still run.
"""

from __future__ import annotations

from ..cost import MatchingInstance
from ..models import MatchResult


def min_cost_flow(instance: MatchingInstance, trace: bool = False) -> MatchResult:
    raise NotImplementedError("min_cost_flow is not implemented yet")
