# YourDoc

A web app that matches patients to healthcare providers they can afford and reach, and compares three algorithms for doing it. CMPSC 463 capstone: healthcare affordability and access.

Each patient has a location, insurance, language and urgency. Each provider has a location, accepted insurance, languages, a limited number of slots and prices. The app matches patients to providers using:

1. **Greedy:** first come, first served (baseline)
2. **Gale-Shapley:** stable matching with provider capacities
3. **Min-cost max-flow:** match as many patients as possible at the lowest total cost

## Team

| Member | Role |
|---|---|
| Sajed | Matching and Backend: models, cost function, greedy, Gale-Shapley, Flask API, tests |
| Savannah | Optimization and Analysis: min-cost max-flow, brute-force checker, benchmarks |
| Mo | Data, Frontend and Delivery: data generator, React map UI, hosting, demo video |

## Structure

```
backend/    Flask API and matching algorithms (see backend/README.md)
frontend/   React app (Mo)
report/     Project report
```

## Quick start

```bash
cd backend
pip install -r requirements.txt
python app.py      # http://localhost:5000
```
