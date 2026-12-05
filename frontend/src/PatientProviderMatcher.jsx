// Main screen: build a scenario (patients + providers), send it to the
// backend, and compare what the three matching algorithms return.
// The algorithms themselves run in the Flask backend (/api/compare).
import { useState } from "react";
import { Users, User, Database, Plus, Play, Settings, Handshake, Network, ListChecks, Shuffle } from "lucide-react";
import { compareAlgorithms, generateData } from "./api";
import {
  ALGORITHMS, INSURANCE, INSURANCE_LABEL, NEIGHBORHOODS, URGENCY_LABEL,
  areaOf, capitalize, locationOf, samplePatients, sampleProviders,
} from "./data";
import "./PatientProviderMatcher.css";

const ICON = { greedy: Settings, gale_shapley: Handshake, min_cost_flow: Network };
const AREAS = Object.keys(NEIGHBORHOODS);
const MAX_PATIENTS = 500;
const MAX_PROVIDERS = 60;

const money = (x) => `$${Number(x).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const price = (x) => (Number.isInteger(x) ? `$${x}` : money(x));
const percent = (x) => (x == null ? "n/a" : `${Math.round(x * 100)}%`);
const splitLangs = (s) => s.split(",").map((x) => x.trim().toLowerCase()).filter(Boolean);
const nextId = (items, prefix) => `${prefix}${Math.max(0, ...items.map((x) => Number(x.id.slice(1)) || 0)) + 1}`;

function Table({ head, rows }) {
  return (
    <div className="scroll"><table>
      <thead><tr>{head.map((h) => <th key={h}>{h}</th>)}</tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  );
}

const Tags = () => <div className="tags"><span className="chip">Synthetic data</span></div>;

function PatientForm({ onSave, onClose }) {
  const [f, setF] = useState({ name: "", insurance: "medicaid", language: "english", urgency: "2", area: AREAS[0] });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const save = () => {
    if (!f.name.trim() || !f.language.trim()) return setErr("Enter a name and a language.");
    onSave({
      name: f.name.trim(), insurance: f.insurance, language: f.language.trim().toLowerCase(),
      urgency: Number(f.urgency), ...locationOf(f.area),
    });
  };
  return (
    <div className="modal" onClick={onClose}><div className="dlg" onClick={(e) => e.stopPropagation()}>
      <h2>Add patient</h2>
      <label htmlFor="pn">Name</label><input id="pn" type="text" value={f.name} onChange={set("name")} placeholder="e.g. Maria Lopez" autoFocus />
      <label htmlFor="pi">Insurance</label>
      <select id="pi" value={f.insurance} onChange={set("insurance")}>{INSURANCE.map((x) => <option key={x} value={x}>{INSURANCE_LABEL[x]}</option>)}</select>
      <label htmlFor="pl">Language</label><input id="pl" type="text" value={f.language} onChange={set("language")} placeholder="e.g. spanish" />
      <label htmlFor="pu">Urgency</label>
      <select id="pu" value={f.urgency} onChange={set("urgency")}>{[3, 2, 1].map((u) => <option key={u} value={u}>{URGENCY_LABEL[u]}</option>)}</select>
      <label htmlFor="pa">Neighborhood</label>
      <select id="pa" value={f.area} onChange={set("area")}>{AREAS.map((a) => <option key={a}>{a}</option>)}</select>
      {err && <p className="err">{err}</p>}
      <div className="acts"><button className="btn" onClick={onClose}>Cancel</button><button className="btn solid small" onClick={save}>Add patient</button></div>
    </div></div>
  );
}

function ProviderForm({ onSave, onClose }) {
  const [f, setF] = useState({ name: "", languages: "english", capacity: "2", area: AREAS[0] });
  const [prices, setPrices] = useState({ medicaid: "0" });  // insurance -> price; a key means "accepted"
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const toggle = (ins) => {
    const next = { ...prices };
    if (ins in next) delete next[ins]; else next[ins] = "0";
    setPrices(next);
  };
  const save = () => {
    const accepts = INSURANCE.filter((x) => x in prices);
    if (!f.name.trim() || !accepts.length || !splitLangs(f.languages).length) {
      return setErr("Enter a name, at least one insurance and one language.");
    }
    if (accepts.some((x) => !(Number(prices[x]) >= 0) || prices[x] === "")) return setErr("Every accepted insurance needs a price of $0 or more.");
    onSave({
      name: f.name.trim(), accepts, languages: splitLangs(f.languages),
      capacity: Math.max(1, parseInt(f.capacity) || 1),
      price: Object.fromEntries(accepts.map((x) => [x, Number(prices[x])])),
      ...locationOf(f.area),
    });
  };
  return (
    <div className="modal" onClick={onClose}><div className="dlg" onClick={(e) => e.stopPropagation()}>
      <h2>Add provider</h2>
      <label htmlFor="dn">Name</label><input id="dn" type="text" value={f.name} onChange={set("name")} placeholder="e.g. Dr. Rivera" autoFocus />
      <label>Accepted insurance and price per visit</label>
      <div className="prices">
        {INSURANCE.map((x) => (
          <div className="price" key={x}>
            <label><input type="checkbox" checked={x in prices} onChange={() => toggle(x)} />{INSURANCE_LABEL[x]}</label>
            {x in prices && <input type="number" min="0" step="1" aria-label={`${INSURANCE_LABEL[x]} price`} value={prices[x]}
              onChange={(e) => setPrices({ ...prices, [x]: e.target.value })} />}
          </div>
        ))}
      </div>
      <label htmlFor="dl">Languages (separate with commas)</label><input id="dl" type="text" value={f.languages} onChange={set("languages")} placeholder="e.g. english, spanish" />
      <label htmlFor="ds">Open slots</label><input id="ds" type="number" min="1" value={f.capacity} onChange={set("capacity")} />
      <label htmlFor="da">Neighborhood</label>
      <select id="da" value={f.area} onChange={set("area")}>{AREAS.map((a) => <option key={a}>{a}</option>)}</select>
      {err && <p className="err">{err}</p>}
      <div className="acts"><button className="btn" onClick={onClose}>Cancel</button><button className="btn solid small" onClick={save}>Add provider</button></div>
    </div></div>
  );
}

export default function PatientProviderMatcher() {
  const [tab, setTab] = useState("build");
  const [pat, setPat] = useState(samplePatients);
  const [prov, setProv] = useState(sampleProviders);
  const [res, setRes] = useState(null);         // backend response, reshaped by algorithm key
  const [sel, setSel] = useState("P1");
  const [all, setAll] = useState({ p: false, d: false });
  const [dlg, setDlg] = useState(null);
  const [gen, setGen] = useState({ p: "40", d: "8" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const dBy = Object.fromEntries(prov.map((d) => [d.id, d]));
  const replaceData = (patients, providers) => { setPat(patients); setProv(providers); setRes(null); setError(""); };

  const loadRandom = async () => {
    const np = Math.min(MAX_PATIENTS, Math.max(1, parseInt(gen.p) || 1));
    const nd = Math.min(MAX_PROVIDERS, Math.max(1, parseInt(gen.d) || 1));
    setBusy(true); setError("");
    try {
      const data = await generateData(np, nd);
      replaceData(
        data.patients.map((p) => ({ ...p, name: `Patient ${p.id}` })),
        data.providers.map((d) => ({ ...d, name: `Clinic ${d.id}` })),
      );
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const run = async () => {
    setBusy(true); setError("");
    try {
      const data = await compareAlgorithms(pat, prov);
      const byKey = {};
      for (const r of data.results) {
        byKey[r.algorithm] = r.assignments
          ? { ...r, byPatient: Object.fromEntries(r.assignments.map((a) => [a.patient, a])) }
          : r;  // { status: "skipped" | "not_implemented", reason? }
      }
      setRes({ params: data.params, byKey });
      setSel(pat[0].id); setTab("compare"); window.scrollTo?.(0, 0);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const shownP = all.p ? pat : pat.slice(0, 3), shownD = all.d ? prov : prov.slice(0, 3);
  const range = (a, k) => (all[k] ? `showing all ${a.length}` : `showing ${a[0]?.id}–${a[Math.min(2, a.length - 1)]?.id} of ${a.length}`);
  const p = pat.find((x) => x.id === sel) || pat[0];
  const done = ALGORITHMS.filter((a) => res?.byKey[a.key]?.byPatient);

  return (
    <div className="pm">
      <header>
        <div className="brand"><Users size={32} />YourDoc · Patient–Provider Matcher</div>
        <nav>
          <button className={tab === "build" ? "on" : ""} onClick={() => setTab("build")}>Build Scenario</button>
          <button className={tab === "compare" ? "on" : ""} onClick={() => setTab("compare")}>Compare Results</button>
        </nav>
      </header>

      {error && <div className="alert" role="alert">{error}</div>}

      {tab === "build" && (
        <main>
          <Tags />
          <h1>Build a matching scenario</h1>
          <p className="lead">Add patients and providers, load the sample, or generate random data around Philadelphia. Then run all three algorithms on the same scenario.</p>
          <div className="bar">
            <button className="btn" disabled={busy} onClick={() => replaceData(samplePatients(), sampleProviders())}><Database size={18} />Use sample data</button>
            <span className="gen">
              <input type="number" min="1" max={MAX_PATIENTS} aria-label="Number of patients" value={gen.p} onChange={(e) => setGen({ ...gen, p: e.target.value })} />patients
              <input type="number" min="1" max={MAX_PROVIDERS} aria-label="Number of providers" value={gen.d} onChange={(e) => setGen({ ...gen, d: e.target.value })} />providers
              <button className="btn" disabled={busy} onClick={loadRandom}><Shuffle size={18} />Generate</button>
            </span>
            <span className="grow" />
            <span className="adds">
              <button className="btn" onClick={() => setDlg("p")}><Plus size={18} />Add patient</button>
              <button className="btn" onClick={() => setDlg("d")}><Plus size={18} />Add provider</button>
            </span>
          </div>
          <div className="grid">
            <section className="panel">
              <h2><Users size={28} />Patients ({pat.length})</h2>
              <p className="sub">People seeking a provider{pat.length ? ` (${range(pat, "p")})` : ""}</p>
              {pat.length ? <Table head={["ID", "Name", "Insurance", "Language", "Urgency", "Area"]} rows={shownP.map((x) => (
                <tr key={x.id}><td>{x.id}</td><td>{x.name}</td><td>{INSURANCE_LABEL[x.insurance]}</td><td>{capitalize(x.language)}</td>
                  <td><span className={`pill ${URGENCY_LABEL[x.urgency]}`}>{URGENCY_LABEL[x.urgency]}</span></td><td>{areaOf(x.lat, x.lng)}</td></tr>))} />
                : <p className="none">No patients yet. Add one or use sample data.</p>}
              {pat.length > 3 && <button className="more" onClick={() => setAll({ ...all, p: !all.p })}>{all.p ? "Show fewer" : "Show all patients"}</button>}
            </section>
            <section className="panel">
              <h2><User size={28} />Providers ({prov.length})</h2>
              <p className="sub">Available providers{prov.length ? ` (${range(prov, "d")})` : ""}</p>
              {prov.length ? <Table head={["ID", "Name", "Price by insurance", "Slots", "Languages", "Area"]} rows={shownD.map((x) => (
                <tr key={x.id}><td>{x.id}</td><td>{x.name}</td>
                  <td>{x.accepts.map((i) => `${INSURANCE_LABEL[i]} ${price(x.price[i])}`).join(", ")}</td><td>{x.capacity}</td>
                  <td>{x.languages.map(capitalize).join(", ")}</td><td>{areaOf(x.lat, x.lng)}</td></tr>))} />
                : <p className="none">No providers yet. Add one or use sample data.</p>}
              {prov.length > 3 && <button className="more" onClick={() => setAll({ ...all, d: !all.d })}>{all.d ? "Show fewer" : "Show all providers"}</button>}
            </section>
          </div>
          <div className="run">
            <button className="btn solid" disabled={busy || !pat.length || !prov.length} onClick={run}>
              <Play size={22} />{busy ? "Running…" : "Run all 3 algorithms"}
            </button>
          </div>
        </main>
      )}

      {tab === "compare" && (
        <main>
          <Tags />
          <h1>Compare matching results</h1>
          {!res ? (
            <div className="empty">No results yet. Build a scenario and run the algorithms.<br /><br /><button className="btn" onClick={() => setTab("build")}>Go to Build Scenario</button></div>
          ) : (<>
            <p className="lead">Results from three matching algorithms on the current scenario ({pat.length} patients, {prov.length} providers).
              Cost of a match = the provider's price for the patient's insurance + ${res.params.alpha} per mile + ${res.params.beta} if they share no language.</p>
            <div className="cards">
              {ALGORITHMS.map((a) => {
                const r = res.byKey[a.key], Ic = ICON[a.key];
                return (
                  <div className="card" key={a.key}>
                    <h3><Ic size={24} />{a.name}</h3>
                    {r?.metrics ? (<>
                      <div className="big">{r.metrics.matched} / {r.metrics.patients} matched</div>
                      <div className="stats"><div>Total cost<b>{money(r.metrics.total_cost)}</b></div><div>Avg. distance<b>{r.metrics.avg_distance_mi} mi</b></div></div>
                      <div className="stats"><div>Blocking pairs<b>{r.metrics.blocking_pairs}</b></div><div>Urgent matched<b>{percent(r.metrics.urgent_match_rate)}</b></div></div>
                    </>) : <div className="skipped">Not run: {r?.reason || "not available yet"}</div>}
                    <p>{a.desc}</p>
                  </div>
                );
              })}
            </div>
            <p className="sub">Blocking pairs: a patient and provider who would both rather be matched to each other. Zero means the matching is stable.</p>
            <div className="sel">
              <label htmlFor="sp" style={{ margin: 0 }}>Selected patient:</label>
              <select id="sp" value={p.id} onChange={(e) => setSel(e.target.value)}>{pat.map((x) => <option key={x.id} value={x.id}>{x.id} – {x.name}</option>)}</select>
            </div>
            <div className="rows">
              {done.map((a) => {
                const m = res.byKey[a.key].byPatient[p.id], d = m && dBy[m.provider];
                return (
                  <div className="row" key={a.key}>
                    <span className="tag">{a.name}</span>
                    <b>{p.name} → {d ? `${d.name} (${d.id})` : "—"}</b>
                    <span>Cost: <b>{m ? money(m.cost) : "—"}</b></span>
                    <span>Distance: <b>{m ? `${m.distance_mi} mi` : "—"}</b></span>
                    <span className="why">{m ? a.why : "Not matched: no open slot at a provider that takes this patient’s insurance."}</span>
                  </div>
                );
              })}
            </div>
            <section className="all">
              <h2><ListChecks size={24} />All assignments ({pat.length} patients)</h2>
              <Table head={["Patient", ...done.map((a) => a.name)]} rows={pat.map((q) => {
                const v = done.map((a) => res.byKey[a.key].byPatient[q.id]?.provider);
                const differ = new Set(v).size > 1;
                return (<tr key={q.id}><td>{q.id} – {q.name}</td>{v.map((x, i) => <td key={i}>{x ? <span className={differ ? "diff" : ""}>{dBy[x]?.name ?? x}</span> : <span className="none">Unmatched</span>}</td>)}</tr>);
              })} />
              <p className="sub" style={{ marginTop: 10 }}>Highlighted cells show where the algorithms disagree.</p>
            </section>
          </>)}
        </main>
      )}

      {dlg === "p" && <PatientForm onClose={() => setDlg(null)} onSave={(x) => { setPat([...pat, { ...x, id: nextId(pat, "P") }]); setRes(null); setDlg(null); }} />}
      {dlg === "d" && <ProviderForm onClose={() => setDlg(null)} onSave={(x) => { setProv([...prov, { ...x, id: nextId(prov, "D") }]); setRes(null); setDlg(null); }} />}
    </div>
  );
}
