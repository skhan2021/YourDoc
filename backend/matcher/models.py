"""
Data models shared by every part of the project.

These classes mirror the JSON format the team agreed on, so the
frontend, the data generator and all three algorithms speak the same
language:

    patient  = { id, lat, lng, insurance, language, urgency }
    provider = { id, lat, lng, accepts[], languages[], capacity, price{} }
    result   = { algorithm, assignments[], unmatched[], runtime_ms }

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class ValidationError(ValueError):
    """Raised when incoming JSON does not match the agreed format."""


def _require(obj: dict, key: str, kind: str, index: int) -> Any:
    """Fetch a required key from a JSON object or raise a readable error."""
    if key not in obj:
        raise ValidationError(f"{kind} #{index} is missing '{key}'")
    return obj[key]


@dataclass
class Patient:
    """Someone looking for care.

    urgency: higher number = more urgent (1 = routine, 3 = urgent).
    Providers use urgency first when deciding which patients to keep.
    """

    id: str
    lat: float
    lng: float
    insurance: str
    language: str
    urgency: int = 1

    @staticmethod
    def from_dict(d: dict, index: int = 0) -> "Patient":
        try:
            return Patient(
                id=str(_require(d, "id", "patient", index)),
                lat=float(_require(d, "lat", "patient", index)),
                lng=float(_require(d, "lng", "patient", index)),
                insurance=str(_require(d, "insurance", "patient", index)).lower(),
                language=str(d.get("language", "english")).lower(),
                urgency=int(d.get("urgency", 1)),
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, ValidationError):
                raise
            raise ValidationError(f"patient #{index} has a bad value: {exc}") from exc

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "lat": self.lat,
            "lng": self.lng,
            "insurance": self.insurance,
            "language": self.language,
            "urgency": self.urgency,
        }


@dataclass
class Provider:
    """A clinic or doctor with a limited number of open slots.

    accepts:  insurance types this provider takes (e.g. "medicaid", "uninsured")
    price:    out-of-pocket cost in dollars for each insurance type
    capacity: how many patients it can take in this round
    """

    id: str
    lat: float
    lng: float
    accepts: list[str]
    languages: list[str]
    capacity: int
    price: dict[str, float]
    name: str = ""

    @staticmethod
    def from_dict(d: dict, index: int = 0) -> "Provider":
        try:
            capacity = int(_require(d, "capacity", "provider", index))
            if capacity < 0:
                raise ValidationError(f"provider #{index} has negative capacity")
            return Provider(
                id=str(_require(d, "id", "provider", index)),
                lat=float(_require(d, "lat", "provider", index)),
                lng=float(_require(d, "lng", "provider", index)),
                accepts=[str(a).lower() for a in _require(d, "accepts", "provider", index)],
                languages=[str(lang).lower() for lang in d.get("languages", ["english"])],
                capacity=capacity,
                price={str(k).lower(): float(v) for k, v in _require(d, "price", "provider", index).items()},
                name=str(d.get("name", "")),
            )
        except (TypeError, ValueError, AttributeError) as exc:
            if isinstance(exc, ValidationError):
                raise
            raise ValidationError(f"provider #{index} has a bad value: {exc}") from exc

    def to_dict(self) -> dict:
        out = {
            "id": self.id,
            "lat": self.lat,
            "lng": self.lng,
            "accepts": list(self.accepts),
            "languages": list(self.languages),
            "capacity": self.capacity,
            "price": dict(self.price),
        }
        if self.name:
            out["name"] = self.name
        return out


@dataclass
class Assignment:
    """One patient matched to one provider."""

    patient: str
    provider: str
    cost: float
    distance_mi: float

    def to_dict(self) -> dict:
        return {
            "patient": self.patient,
            "provider": self.provider,
            "cost": round(self.cost, 2),
            "distance_mi": round(self.distance_mi, 2),
        }


@dataclass
class MatchResult:
    """What every algorithm returns, so results can be compared side by side.

    trace: optional step-by-step log (used for the report's toy examples
    and for animating the algorithm in the UI).
    """

    algorithm: str
    assignments: list[Assignment]
    unmatched: list[str]
    runtime_ms: float = 0.0
    trace: list[dict] = field(default_factory=list)

    def provider_of(self) -> dict[str, str]:
        """patient id -> provider id, for quick lookups."""
        return {a.patient: a.provider for a in self.assignments}

    def to_dict(self, include_trace: bool = False) -> dict:
        out = {
            "algorithm": self.algorithm,
            "assignments": [a.to_dict() for a in self.assignments],
            "unmatched": list(self.unmatched),
            "runtime_ms": round(self.runtime_ms, 3),
        }
        if include_trace:
            out["trace"] = self.trace
        return out


def parse_instance(payload: dict) -> tuple[list[Patient], list[Provider]]:
    """Turn a JSON body {patients: [...], providers: [...]} into objects.

    Also checks that ids are unique, because every algorithm uses ids
    as dictionary keys.
    """
    if not isinstance(payload, dict):
        raise ValidationError("request body must be a JSON object")
    raw_patients = payload.get("patients")
    raw_providers = payload.get("providers")
    if not isinstance(raw_patients, list) or not isinstance(raw_providers, list):
        raise ValidationError("body needs 'patients' and 'providers' lists")

    patients = [Patient.from_dict(p, i) for i, p in enumerate(raw_patients)]
    providers = [Provider.from_dict(d, i) for i, d in enumerate(raw_providers)]

    for kind, items in (("patient", patients), ("provider", providers)):
        seen: set[str] = set()
        for item in items:
            if item.id in seen:
                raise ValidationError(f"duplicate {kind} id '{item.id}'")
            seen.add(item.id)

    return patients, providers
