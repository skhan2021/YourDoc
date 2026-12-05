# YourDoc frontend

React app (Vite) by Mo. It builds a scenario of patients and providers and shows how the three matching algorithms compare. The algorithms run in the Flask backend; this app calls `/api/compare` and `/api/generate`.

## Run it

Start the backend first, in its own terminal:

```bash
cd backend
pip install -r requirements.txt
python app.py            # http://localhost:5000
```

Then the frontend:

```bash
cd frontend
npm install
npm run dev              # open the URL it prints, usually http://localhost:5173
```

Vite forwards every `/api/...` request to `http://localhost:5000` (see `vite.config.js`), so no extra setup is needed. To use a backend somewhere else, set `VITE_API_URL`, for example `VITE_API_URL=http://localhost:5001 npm run dev`.

## Files

| File | What it does |
| --- | --- |
| `src/PatientProviderMatcher.jsx` | The whole screen: Build Scenario and Compare Results tabs, add-patient and add-provider forms |
| `src/PatientProviderMatcher.css` | Styles for that screen |
| `src/api.js` | Calls to the backend, with readable errors when it isn't running |
| `src/data.js` | Sample data, neighborhoods, insurance and urgency labels, algorithm descriptions |

## Other commands

```bash
npm run lint      # check code style
npm run build     # production build in dist/
npm run preview   # serve the build (also forwards /api to the backend)
```
