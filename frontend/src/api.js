// Calls to the Flask backend. In development, Vite forwards /api to
// http://localhost:5000 (see vite.config.js). Set VITE_API_URL to point
// somewhere else, e.g. VITE_API_URL=http://localhost:5001 npm run dev.

const BASE = import.meta.env.VITE_API_URL ?? "";
const UNREACHABLE = "Can't reach the backend. Start it in another terminal with: cd backend && python app.py";

async function post(path, body) {
  let response;
  try {
    response = await fetch(`${BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error(UNREACHABLE);
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    // The Vite proxy answers 5xx without a JSON body when Flask isn't running.
    if (!data?.error && response.status >= 500) throw new Error(UNREACHABLE);
    throw new Error(data?.error || `Backend error (HTTP ${response.status})`);
  }
  return data;
}

/** Random patients and providers around Philadelphia. */
export const generateData = (numPatients, numProviders) =>
  post("/api/generate", { num_patients: numPatients, num_providers: numProviders });

/** Runs all three algorithms on the same data; returns { params, results }. */
export const compareAlgorithms = (patients, providers) =>
  post("/api/compare", { patients, providers });
