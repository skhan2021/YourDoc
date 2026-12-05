"""
YourDoc backend: Flask API that runs the matching algorithms.

Endpoints (all JSON):
    GET  /api/health                  -> {"status": "ok", "algorithms": [...]}
    GET  /api/sample                  -> the small toy dataset (report section 5)
    POST /api/generate                -> random patients and providers
         body: {"num_patients": 40, "num_providers": 8, "seed": 1}
    POST /api/match                   -> run ONE algorithm
         body: {"algorithm": "gale_shapley", "patients": [...], "providers": [...],
                "params": {"alpha": 2, "beta": 25}, "trace": false}
    POST /api/compare                 -> run EVERY algorithm on the same data
         body: {"patients": [...], "providers": [...], "params": {...}}

Run:  python app.py   (serves on http://localhost:5000)

Owner: Sajed (Matching and Backend)
"""

from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, jsonify, request

from data.generator import generate
from matcher import CostParams, MatchingInstance, ValidationError, parse_instance
from matcher.algorithms import ALGORITHMS, EDGE_LIMITS
from matcher.metrics import summarize

SAMPLE_PATH = Path(__file__).parent / "data" / "sample_small.json"

# Keeps a single request from hanging the server. P * D eligible pairs are
# built per request; 2,000 x 300 is about 600k pairs, still well under a second.
MAX_PATIENTS = 2000
MAX_PROVIDERS = 300

app = Flask(__name__)


@app.after_request
def allow_frontend(response):
    """Let the React dev server (a different port) call this API."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


class BadRequest(Exception):
    pass


class TooLarge(Exception):
    """The input is too big for this algorithm to finish in a few seconds."""


@app.errorhandler(TooLarge)
def too_large(exc):
    return jsonify({"error": str(exc)}), 413


@app.errorhandler(BadRequest)
@app.errorhandler(ValidationError)
def bad_request(exc):
    return jsonify({"error": str(exc)}), 400


def _body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise BadRequest("send a JSON object with Content-Type: application/json")
    return data


def _build_instance(body: dict) -> MatchingInstance:
    """Parse and check the request, then precompute the cost table."""
    patients, providers = parse_instance(body)
    if len(patients) > MAX_PATIENTS or len(providers) > MAX_PROVIDERS:
        raise BadRequest(f"limit is {MAX_PATIENTS} patients and {MAX_PROVIDERS} providers")
    try:
        params = CostParams.from_dict(body.get("params"))
    except (TypeError, ValueError) as exc:
        raise BadRequest(f"bad params: {exc}") from exc
    return MatchingInstance(patients, providers, params)


def _run(name: str, instance: MatchingInstance, trace: bool) -> dict:
    """Run one algorithm and attach its summary numbers."""
    limit = EDGE_LIMITS.get(name)
    if limit is not None and instance.num_edges > limit:
        raise TooLarge(f"{name} is limited to {limit:,} eligible patient-provider pairs "
                       f"in the API (this input has {instance.num_edges:,}); use fewer patients or providers")
    result = ALGORITHMS[name](instance, trace=trace)
    out = result.to_dict(include_trace=trace)
    out["metrics"] = summarize(instance, result)
    return out


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "algorithms": list(ALGORITHMS)})


@app.get("/api/sample")
def sample():
    with SAMPLE_PATH.open() as f:
        return jsonify(json.load(f))


@app.post("/api/generate")
def generate_data():
    body = request.get_json(silent=True) or {}
    try:
        num_patients = int(body.get("num_patients", 40))
        num_providers = int(body.get("num_providers", 8))
        seed = body.get("seed")
        seed = int(seed) if seed is not None else None
    except (TypeError, ValueError) as exc:
        raise BadRequest(f"bad generate options: {exc}") from exc
    if not (1 <= num_patients <= MAX_PATIENTS and 1 <= num_providers <= MAX_PROVIDERS):
        raise BadRequest(f"num_patients must be 1-{MAX_PATIENTS}, num_providers 1-{MAX_PROVIDERS}")
    return jsonify(generate(num_patients, num_providers, seed))


@app.post("/api/match")
def match():
    body = _body()
    name = body.get("algorithm", "gale_shapley")
    if name not in ALGORITHMS:
        raise BadRequest(f"unknown algorithm '{name}'; choose from {list(ALGORITHMS)}")
    instance = _build_instance(body)
    try:
        out = _run(name, instance, bool(body.get("trace", False)))
    except NotImplementedError as exc:
        return jsonify({"error": str(exc), "algorithm": name}), 501
    out["params"] = instance.params.to_dict()
    return jsonify(out)


@app.post("/api/compare")
def compare():
    body = _body()
    instance = _build_instance(body)
    results = []
    for name in ALGORITHMS:
        try:
            results.append(_run(name, instance, trace=False))
        except NotImplementedError:
            results.append({"algorithm": name, "status": "not_implemented"})
        except TooLarge as exc:
            results.append({"algorithm": name, "status": "skipped", "reason": str(exc)})
    return jsonify({"params": instance.params.to_dict(), "results": results})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
