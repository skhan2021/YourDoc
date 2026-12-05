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

# Largest input (number of eligible patient-provider pairs) the API will
# run each algorithm on, so a slow algorithm can't freeze the app on a big
# request. Algorithms not listed have no limit. Min-cost flow is expected
# to be much slower than the other two; adjust this once it is written.
EDGE_LIMITS = {
    "min_cost_flow": 100_000,
}

__all__ = ["ALGORITHMS", "EDGE_LIMITS", "greedy_match", "gale_shapley", "min_cost_flow"]
