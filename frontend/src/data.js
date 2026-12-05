// Shared constants, sample data and display helpers for the frontend.
// Field names match the backend API (see backend/README.md):
//   patient  = { id, name, lat, lng, insurance, language, urgency }
//   provider = { id, name, lat, lng, accepts[], languages[], capacity, price{} }

export const INSURANCE = ["medicaid", "medicare", "private", "uninsured"];
export const INSURANCE_LABEL = { medicaid: "Medicaid", medicare: "Medicare", private: "Private", uninsured: "Uninsured" };

// Backend urgency: 1 = routine ... 3 = urgent.
export const URGENCY_LABEL = { 3: "High", 2: "Medium", 1: "Low" };

// Approximate centers of Philadelphia neighborhoods, used to place
// patients and providers without typing coordinates.
export const NEIGHBORHOODS = {
  "Center City": [39.9526, -75.1652],
  "University City": [39.9522, -75.1932],
  "West Philly": [39.96, -75.225],
  "South Philly": [39.925, -75.169],
  "Fishtown": [39.972, -75.134],
  "Kensington": [39.993, -75.126],
  "North Philly": [39.99, -75.155],
  "Germantown": [40.038, -75.173],
  "Manayunk": [40.026, -75.224],
  "Northeast Philly": [40.056, -75.059],
};

export const ALGORITHMS = [
  {
    key: "greedy",
    name: "Greedy",
    desc: "First come, first served: each patient, in arrival order, takes the cheapest provider that still has an open slot.",
    why: "Took the cheapest provider that still had an open slot when this patient arrived.",
  },
  {
    key: "gale_shapley",
    name: "Gale–Shapley",
    desc: "Stable matching: patients apply to providers cheapest-first; a full provider keeps the most urgent (then closest) patients.",
    why: "Stable: no provider this patient would prefer would rather have them than one of its own patients.",
  },
  {
    key: "min_cost_flow",
    name: "Min-Cost Max-Flow",
    desc: "Network optimization: matches as many patients as possible, then picks the matching with the lowest total cost.",
    why: "Part of the matching that serves the most patients at the lowest total cost.",
  },
];

export const capitalize = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/** Nearest neighborhood name for a point, for showing generated data. */
export function areaOf(lat, lng) {
  let best = null;
  let bestDist = Infinity;
  for (const [name, [a, b]] of Object.entries(NEIGHBORHOODS)) {
    const d = (lat - a) ** 2 + ((lng - b) * Math.cos((lat * Math.PI) / 180)) ** 2;
    if (d < bestDist) [best, bestDist] = [name, d];
  }
  return best;
}

const at = (area) => ({ lat: NEIGHBORHOODS[area][0], lng: NEIGHBORHOODS[area][1] });

const SAMPLE_PATIENTS = [
  ["Maria Lopez", "medicaid", "english", 3, "Kensington"],
  ["Ahmed Khan", "private", "spanish", 2, "Northeast Philly"],
  ["Grace Chen", "medicare", "english", 1, "Center City"],
  ["Tom Reyes", "uninsured", "english", 2, "South Philly"],
  ["Priya Nair", "private", "english", 3, "University City"],
  ["Luis Ortega", "medicaid", "spanish", 1, "Kensington"],
  ["Sara Novak", "uninsured", "spanish", 3, "Fishtown"],
  ["James Okoye", "medicare", "english", 2, "Germantown"],
  ["Hana Sato", "private", "english", 1, "Manayunk"],
  ["Dana Fisher", "medicaid", "english", 2, "West Philly"],
];

const SAMPLE_PROVIDERS = [
  ["Dr. Rivera", { medicaid: 0, medicare: 10, uninsured: 25 }, ["english", "spanish"], 2, "Kensington"],
  ["Dr. Patel", { medicare: 20, private: 40 }, ["english"], 2, "University City"],
  ["Dr. Weiss", { medicaid: 10, private: 55, uninsured: 90 }, ["english", "spanish"], 2, "South Philly"],
  ["Dr. Brooks", { medicaid: 5, medicare: 15, private: 35 }, ["english"], 2, "Center City"],
];

export const samplePatients = () =>
  SAMPLE_PATIENTS.map(([name, insurance, language, urgency, area], i) => ({
    id: `P${i + 1}`, name, insurance, language, urgency, ...at(area),
  }));

export const sampleProviders = () =>
  SAMPLE_PROVIDERS.map(([name, price, languages, capacity, area], j) => ({
    id: `D${j + 1}`, name, accepts: Object.keys(price), price, languages, capacity, ...at(area),
  }));

export { at as locationOf };
