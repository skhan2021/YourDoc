Demo Link: https://pennstateoffice365-my.sharepoint.com/personal/mfa6014_psu_edu/_layouts/15/stream.aspx?id=%2Fpersonal%2Fmfa6014%5Fpsu%5Fedu%2FDocuments%2FVideos%2FDemoMyDocCmpsc463%2Emp4&referrer=StreamWebApp%2EWeb&referrerScenario=AddressBarCopied%2Eview%2Ec133bb66%2De729%2D4324%2D9516%2D3a971f97c6d1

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
| Savannah | Optimization and Analysis: min-cost max-flow, benchmarks and results analysis |
| Mo | Data, Frontend and Delivery: React frontend, data generator, hosting, demo video |

## Structure

```
backend/    Flask API and matching algorithms (see backend/README.md)
frontend/   React app that calls the backend (see frontend/README.md)
report/     Project report
```

## Quick start

Run the backend and the frontend in two terminals.

```bash
# Terminal 1: backend
cd backend
pip install -r requirements.txt
python app.py                # http://localhost:5000

# Terminal 2: frontend
cd frontend
npm install
npm run dev                  # open the URL it prints (usually http://localhost:5173)
```

Tests: `cd backend && python -m pytest -q`. Step-by-step toy example for the report: `python backend/scripts/run_toy.py`.
