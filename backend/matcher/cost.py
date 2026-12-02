"""
Distance, eligibility and the shared cost function.

Every algorithm (greedy, Gale-Shapley, min-cost flow) reads costs from
the same precomputed table, so they are compared on exactly the same
numbers.

    cost(p, d) = price_d(insurance_p) + alpha * miles(p, d) + beta * [no shared language]

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .models import Patient, Provider

EARTH_RADIUS_MI = 3958.8


@dataclass(frozen=True)
class CostParams:
    """Weights in the cost function.

    alpha: dollars charged per mile of travel (turns distance into dollars
           so it can be added to the price).
    beta:  dollar penalty when patient and provider share no language.

    PLACEHOLDER VALUES - the team picks the final ones together.
    """

    alpha: float = 2.0
    beta: float = 25.0

    @staticmethod
    def from_dict(d: dict | None) -> "CostParams":
        d = d or {}
        alpha = float(d.get("alpha", CostParams.alpha))
        beta = float(d.get("beta", CostParams.beta))
        if alpha < 0 or beta < 0:
            raise ValueError("alpha and beta must be non-negative")
        return CostParams(alpha=alpha, beta=beta)

    def to_dict(self) -> dict:
        return {"alpha": self.alpha, "beta": self.beta}


@dataclass(frozen=True)
class Edge:
    """An allowed patient -> provider pairing and what it costs."""

    cost: float
    miles: float


def haversine_miles(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Straight-line ("as the crow flies") distance in miles. O(1)."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    return 2 * EARTH_RADIUS_MI * math.asin(math.sqrt(a))


def is_eligible(patient: Patient, provider: Provider) -> bool:
    """A patient may only see a provider that takes their insurance,
    has a listed price for it, and has at least one slot."""
    return (
        provider.capacity > 0
        and patient.insurance in provider.accepts
        and patient.insurance in provider.price
    )


def match_cost(patient: Patient, provider: Provider, params: CostParams) -> Edge:
    """Cost of sending this patient to this provider. O(1) apart from
    the language check, which is O(number of provider languages)."""
    miles = haversine_miles(patient.lat, patient.lng, provider.lat, provider.lng)
    price = provider.price[patient.insurance]
    language_penalty = 0.0 if patient.language in provider.languages else params.beta
    return Edge(cost=price + params.alpha * miles + language_penalty, miles=miles)


class MatchingInstance:
    """Patients, providers and every eligible pairing with its cost.

    Built once per request, then handed to whichever algorithm runs.

    edges[patient_id][provider_id] -> Edge   (only eligible pairs appear)

    Building it is O(P * D), where P = patients and D = providers.
    """

    def __init__(self, patients: list[Patient], providers: list[Provider], params: CostParams | None = None):
        self.patients = patients
        self.providers = providers
        self.params = params or CostParams()

        self.patient_by_id = {p.id: p for p in patients}
        self.provider_by_id = {d.id: d for d in providers}
        # Position in the input list = arrival order (first come, first served).
        self.arrival = {p.id: i for i, p in enumerate(patients)}

        self.edges: dict[str, dict[str, Edge]] = {}
        for p in patients:
            row: dict[str, Edge] = {}
            for d in providers:
                if is_eligible(p, d):
                    row[d.id] = match_cost(p, d, self.params)
            self.edges[p.id] = row

    def edge(self, patient_id: str, provider_id: str) -> Edge | None:
        return self.edges.get(patient_id, {}).get(provider_id)

    @property
    def num_edges(self) -> int:
        return sum(len(row) for row in self.edges.values())
