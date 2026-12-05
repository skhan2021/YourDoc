# YourDoc backend

Flask API plus the matching engine. Owner: Sajed (Matching and Backend).

## Run it

```bash
cd backend
pip install -r requirements.txt
python app.py              # API at http://localhost:5000
python -m pytest -q        # run all tests
python scripts/run_toy.py  # step-by-step toy example as Markdown (report section 5)
```

## Endpoints

| Method | Path | Body | Returns |
|---|---|---|---|
| GET | `/api/health` | – | status and algorithm names |
| GET | `/api/sample` | – | the 5-patient toy dataset |
| POST | `/api/generate` | `{num_patients, num_providers, seed}` | random patients and providers |
| POST | `/api/match` | `{algorithm, patients, providers, params?, trace?}` | one result + metrics |
| POST | `/api/compare` | `{patients, providers, params?}` | every algorithm's result + metrics |

`algorithm` is `greedy`, `gale_shapley` or `min_cost_flow`. `params` is optional: `{"alpha": 2, "beta": 25}` (dollars per mile, language-mismatch penalty). `trace: true` adds a step-by-step log the UI can animate.

Bad input gets HTTP 400 with `{"error": "..."}`. An algorithm that isn't written yet gets 501 from `/api/match` and `"status": "not_implemented"` in `/api/compare`. Min-cost max-flow will be much slower than the others, so the API only runs it up to 100,000 eligible patient–provider pairs (`EDGE_LIMITS` in `matcher/algorithms/__init__.py`): above that, `/api/match` returns 413 and `/api/compare` lists it as `"status": "skipped"` while the other two still run.

Example result:

```json
{
  "algorithm": "gale_shapley",
  "assignments": [{ "patient": "P2", "provider": "D1", "cost": 0.71, "distance_mi": 0.36 }],
  "unmatched": ["P5"],
  "runtime_ms": 0.1,
  "metrics": { "matched": 4, "match_rate": 0.8, "total_cost": 150.83, "avg_cost": 37.71,
               "avg_distance_mi": 0.73, "max_distance_mi": 1.9, "max_cost": 120.87,
               "urgent_match_rate": 1.0, "blocking_pairs": 0, "runtime_ms": 0.1 }
}
```

## Code structure

| File | What it does | Owner |
|---|---|---|
| `app.py` | Flask routes, input checks, CORS for the React dev server | Sajed |
| `matcher/models.py` | Patient, Provider, Assignment, MatchResult; JSON parsing and validation | Sajed |
| `matcher/cost.py` | Distance (haversine), eligibility, cost function, `MatchingInstance` cost table | Sajed |
| `matcher/preferences.py` | How patients rank providers and providers rank patients | Sajed |
| `matcher/algorithms/greedy.py` | First-come-first-served baseline | Sajed |
| `matcher/algorithms/gale_shapley.py` | Stable matching with capacities | Sajed |
| `matcher/algorithms/min_cost_flow.py` | Min-cost max-flow (stub with the contract to follow) | Savannah |
| `matcher/stability.py` | Validity check and blocking-pair finder | Sajed |
| `matcher/metrics.py` | Summary numbers for the comparison table | Sajed |
| `data/sample_small.json` | Toy dataset for hand verification | Sajed |
| `data/generator.py` | Random Philadelphia data (placeholder) | Mo |
| `tests/` | pytest suite, including a brute-force check of Gale-Shapley | Sajed |
| `scripts/run_toy.py` | Prints the toy example as report-ready tables | Sajed |

## Algorithms and complexity

P = patients, D = providers, C = largest provider capacity.

| Algorithm | Idea | Time |
|---|---|---|
| Cost table (shared) | Price + α·miles + β·language mismatch for every eligible pair | O(P·D) |
| Greedy | Patients in arrival order take the cheapest open eligible slot | O(P·D) |
| Gale-Shapley | Patients propose cheapest-first; full providers drop their least-preferred patient (urgency, then distance) | O(P·D·(log D + log C)) |
| Blocking-pair check | Every eligible pair checked against each provider's least-liked patient | O(P·D) |

Gale-Shapley always returns a stable matching (no blocking pairs) that is the best stable outcome for every patient. `tests/test_gale_shapley.py` confirms this by brute force on 60 small random cases.

## For Savannah

Implement `min_cost_flow()` in `matcher/algorithms/min_cost_flow.py`. The docstring there lists what `instance` gives you and what to return. It's already registered, so `/api/match`, `/api/compare` and the frontend pick it up as soon as it stops raising `NotImplementedError`. `metrics.summarize()` and `stability.find_blocking_pairs()` work on any result, and `tests/conftest.py` has `all_valid_matchings()` for a brute-force check.

## How the frontend uses it

The React app (`frontend/`) sends the scenario to `/api/compare` and shows each algorithm's `assignments` and `metrics`, and uses `/api/generate` for random data. In development, Vite forwards `/api` to this server. To replace `data/generator.py`, keep the `generate(num_patients, num_providers, seed)` signature and the output format.

**Still to decide as a team:** the final α and β in `matcher/cost.py` (currently $2 per mile and a $25 language penalty).
