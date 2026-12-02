"""
Who prefers whom.

Gale-Shapley and the stability checker must agree on these rankings,
so both live here.

Patients rank providers by cost (cheapest first).
Providers rank patients by urgency (most urgent first), then distance
(closest first), then arrival order (earliest first).

Every comparison ends in a tie-breaker on id or arrival order, so the
rankings are strict and the results are deterministic.

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

from .cost import MatchingInstance


def patient_key(instance: MatchingInstance, patient_id: str, provider_id: str) -> tuple:
    """Smaller key = the patient likes this provider more."""
    edge = instance.edges[patient_id][provider_id]
    return (edge.cost, provider_id)


def patient_preference_list(instance: MatchingInstance, patient_id: str) -> list[str]:
    """Eligible providers, best first. O(k log k) for k eligible providers."""
    row = instance.edges[patient_id]
    return sorted(row, key=lambda d: patient_key(instance, patient_id, d))


def patient_prefers(instance: MatchingInstance, patient_id: str, new_provider: str, current: str | None) -> bool:
    """True if the patient would rather have new_provider than current.
    Being unmatched (current=None) is worse than any eligible provider."""
    if new_provider not in instance.edges[patient_id]:
        return False
    if current is None:
        return True
    return patient_key(instance, patient_id, new_provider) < patient_key(instance, patient_id, current)


def provider_key(instance: MatchingInstance, provider_id: str, patient_id: str) -> tuple:
    """Larger key = the provider likes this patient more.

    (urgency, -miles, -arrival): more urgent wins, then closer, then
    whoever arrived first.
    """
    patient = instance.patient_by_id[patient_id]
    edge = instance.edges[patient_id][provider_id]
    return (patient.urgency, -edge.miles, -instance.arrival[patient_id])


def provider_prefers(instance: MatchingInstance, provider_id: str, new_patient: str, old_patient: str) -> bool:
    """True if the provider would rather have new_patient than old_patient."""
    return provider_key(instance, provider_id, new_patient) > provider_key(instance, provider_id, old_patient)
