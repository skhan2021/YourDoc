import pytest

from matcher import CostParams, MatchingInstance, Patient, Provider
from matcher.cost import haversine_miles, is_eligible, match_cost


def make_provider(**overrides):
    base = dict(id="D", lat=40.0, lng=-75.0, accepts=["medicaid"], languages=["english"],
                capacity=1, price={"medicaid": 10})
    base.update(overrides)
    return Provider(**base)


def make_patient(**overrides):
    base = dict(id="P", lat=40.0, lng=-75.0, insurance="medicaid", language="english", urgency=1)
    base.update(overrides)
    return Patient(**base)


def test_distance_to_self_is_zero():
    assert haversine_miles(39.95, -75.16, 39.95, -75.16) == 0


def test_one_degree_of_latitude_is_about_69_miles():
    assert haversine_miles(39.0, -75.0, 40.0, -75.0) == pytest.approx(69.09, abs=0.05)


def test_insurance_must_be_accepted():
    assert is_eligible(make_patient(insurance="medicaid"), make_provider())
    assert not is_eligible(make_patient(insurance="private"), make_provider())


def test_full_provider_is_not_eligible():
    assert not is_eligible(make_patient(), make_provider(capacity=0))


def test_cost_adds_price_travel_and_language_penalty():
    params = CostParams(alpha=2.0, beta=25.0)
    patient = make_patient(lat=39.0, language="spanish")   # 69.09 miles south, no shared language
    edge = match_cost(patient, make_provider(), params)
    assert edge.miles == pytest.approx(69.09, abs=0.05)
    assert edge.cost == pytest.approx(10 + 2.0 * edge.miles + 25.0)


def test_no_language_penalty_when_language_is_shared():
    edge = match_cost(make_patient(), make_provider(), CostParams(alpha=0, beta=25))
    assert edge.cost == 10


def test_instance_only_keeps_eligible_pairs():
    patients = [make_patient(id="P1"), make_patient(id="P2", insurance="private")]
    providers = [make_provider(id="D1"), make_provider(id="D2", capacity=0)]
    inst = MatchingInstance(patients, providers)
    assert set(inst.edges["P1"]) == {"D1"}
    assert inst.edges["P2"] == {}
    assert inst.num_edges == 1
