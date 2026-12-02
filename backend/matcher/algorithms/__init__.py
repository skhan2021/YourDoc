"""
Registry of matching algorithms.

The API looks algorithms up by name here, so adding a new one only
means writing the function and adding a line below.

Every algorithm has the same signature:
    fn(instance: MatchingInstance, trace: bool = False) -> MatchResult
"""

from .gale_shapley import gale_shapley
from .greedy import greedy_match
from .min_cost_flow import min_cost_flow

ALGORITHMS = {
    "greedy": greedy_match,
    "gale_shapley": gale_shapley,
    "min_cost_flow": min_cost_flow,
}

__all__ = ["ALGORITHMS", "greedy_match", "gale_shapley", "min_cost_flow"]
