import pytest

import app as app_module
from app import app
from conftest import load_sample


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_health_lists_all_algorithms(client):
    body = client.get("/api/health").get_json()
    assert body["algorithms"] == ["greedy", "gale_shapley", "min_cost_flow"]


def test_sample_dataset(client):
    body = client.get("/api/sample").get_json()
    assert len(body["patients"]) == 5 and len(body["providers"]) == 3


def test_match_greedy_on_sample(client):
    body = client.post("/api/match", json={**load_sample(), "algorithm": "greedy"}).get_json()
    assert len(body["assignments"]) == 4
    assert body["metrics"]["blocking_pairs"] == 2
    assert "trace" not in body


def test_match_gale_shapley_with_trace(client):
    body = client.post("/api/match", json={**load_sample(), "algorithm": "gale_shapley",
                                           "trace": True}).get_json()
    assert body["metrics"]["blocking_pairs"] == 0
    assert body["trace"][0]["action"] == "proposes"


def test_custom_params_change_costs(client):
    data = load_sample()
    cheap = client.post("/api/match", json={**data, "algorithm": "greedy",
                                            "params": {"alpha": 0, "beta": 0}}).get_json()
    assert cheap["params"] == {"alpha": 0.0, "beta": 0.0}
    assert cheap["assignments"][0]["cost"] == 0  # P1 -> D1 is free for Medicaid


def test_compare_runs_everything(client):
    body = client.post("/api/compare", json=load_sample()).get_json()
    by_name = {r["algorithm"]: r for r in body["results"]}
    assert by_name["greedy"]["metrics"]["matched"] == 4
    assert by_name["gale_shapley"]["metrics"]["blocking_pairs"] == 0
    assert by_name["min_cost_flow"]["metrics"]["total_cost"] == 91.7


def test_match_min_cost_flow_with_trace(client):
    body = client.post("/api/match", json={**load_sample(), "algorithm": "min_cost_flow",
                                           "trace": True}).get_json()
    assert body["metrics"]["matched"] == 4
    assert body["trace"][-1]["path"] == "P5 -> D3 -> P3 -> D2"


def test_large_inputs_skip_min_cost_flow(client, monkeypatch):
    monkeypatch.setitem(app_module.EDGE_LIMITS, "min_cost_flow", 3)
    body = client.post("/api/compare", json=load_sample()).get_json()
    by_name = {r["algorithm"]: r for r in body["results"]}
    assert by_name["min_cost_flow"]["status"] == "skipped"
    assert by_name["greedy"]["metrics"]["matched"] == 4  # the others still run
    resp = client.post("/api/match", json={**load_sample(), "algorithm": "min_cost_flow"})
    assert resp.status_code == 413


def test_generate_is_repeatable_with_seed(client):
    a = client.post("/api/generate", json={"num_patients": 10, "num_providers": 3, "seed": 7}).get_json()
    b = client.post("/api/generate", json={"num_patients": 10, "num_providers": 3, "seed": 7}).get_json()
    assert a == b and len(a["patients"]) == 10


@pytest.mark.parametrize("payload, message", [
    ({"algorithm": "nope", "patients": [], "providers": []}, "unknown algorithm"),
    ({"patients": []}, "'patients' and 'providers'"),
    ({"patients": [{"id": "P1", "lat": 1, "lng": 1}], "providers": []}, "missing 'insurance'"),
    ({"patients": [{"id": "P1", "lat": 1, "lng": 1, "insurance": "x"},
                   {"id": "P1", "lat": 1, "lng": 1, "insurance": "x"}], "providers": []}, "duplicate"),
    ({"patients": [], "providers": [], "params": {"alpha": -1}}, "bad params"),
])
def test_bad_requests_get_400(client, payload, message):
    resp = client.post("/api/match", json=payload)
    assert resp.status_code == 400
    assert message in resp.get_json()["error"]


def test_non_json_body_gets_400(client):
    resp = client.post("/api/match", data="hello", content_type="text/plain")
    assert resp.status_code == 400
