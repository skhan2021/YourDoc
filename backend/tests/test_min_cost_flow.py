import random
from collections import Counter

import pytest

from matcher.algorithms.brute_force import brute_force
from matcher.algorithms.gale_shapley import gale_shapley
from matcher.algorithms.greedy import greedy_match
from matcher.algorithms.min_cost_flow import min_cost_flow
from matcher.cost import MatchingInstance
from matcher.models import Patient, Provider

INSURANCE = ["medicaid", "private", "uninsured"]
LANGUAGES = ["english", "spanish"]

#make some random test
def random_instance(seed):
    r = random.Random(seed)

    def point():
        return {"lat": r.uniform(39.9, 40.0), "lng": r.uniform(-75.2, -75.1)}

    patients = [Patient(id=f"P{i}", **point(), insurance=r.choice(INSURANCE),
                        language=r.choice(LANGUAGES))
                for i in range(r.randint(0, 7))]
    providers = []
    for j in range(r.randint(0, 4)):
        accepts = r.sample(INSURANCE, r.randint(1, 3))
        providers.append(Provider(id=f"D{j}", **point(), accepts=accepts,
                                  languages=r.sample(LANGUAGES, r.randint(1, 2)),
                                  capacity=r.randint(0, 3),
                                  price={k: r.randint(0, 100) for k in accepts}))
    return MatchingInstance(patients, providers)


def total_cost(result):
    return sum(a.cost for a in result.assignments)


@pytest.mark.parametrize("seed", range(500))
def test_matches_brute_force(seed):
    instance = random_instance(seed)
    result = min_cost_flow(instance)
    count, total = brute_force(instance)

    assert len(result.assignments) == count
    # The solver works in cents, so allow under a cent per assignment.
    assert total_cost(result) == pytest.approx(total, abs=0.01 * count + 1e-9)

    # Feasibility: eligibility, capacity, each patient appears exactly once.
    for a in result.assignments:
        assert instance.edge(a.patient, a.provider) is not None
    for provider_id, load in Counter(a.provider for a in result.assignments).items():
        assert load <= instance.provider_by_id[provider_id].capacity
    seen = [a.patient for a in result.assignments] + result.unmatched
    assert sorted(seen) == sorted(instance.patient_by_id)

    # Neither other algorithm can match more, or match as many for less.
    for algorithm in (greedy_match, gale_shapley):
        other = algorithm(instance)
        assert len(other.assignments) <= count
        if len(other.assignments) == count:
            assert total_cost(result) <= total_cost(other) + 0.01 * count + 1e-9


def test_reroutes_earlier_patient():
    """P1 prefers D1, but must move to D2 so that P2 can be matched at all."""
    def patient(pid, insurance):
        return Patient(pid, 40.0, -75.0, insurance, "english")

    def provider(did, price):
        return Provider(did, 40.0, -75.0, list(price), ["english"], 1, price)

    instance = MatchingInstance(
        [patient("P1", "private"), patient("P2", "medicaid")],
        [provider("D1", {"private": 1, "medicaid": 10}), provider("D2", {"private": 50})])
    assert min_cost_flow(instance).provider_of() == {"P1": "D2", "P2": "D1"}