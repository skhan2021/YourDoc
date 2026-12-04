import { useState } from "react";
import { Users, User, Database, Plus, Play, Settings, Handshake, Network, ListChecks } from "lucide-react";

const INS = ["Aetna", "Blue Cross", "Cigna"];
const URG = { High: 0, Medium: 1, Low: 2 };
const NAMES = ["Greedy", "Gale–Shapley", "Min-Cost Max-Flow"];
const ICON = { Greedy: Settings, "Gale–Shapley": Handshake, "Min-Cost Max-Flow": Network };
const DESC = {
  Greedy: "A simple, fast approach that assigns each patient to the best available provider in order.",
  "Gale–Shapley": "A stable matching method where patients and providers propose to each other to find mutually acceptable matches.",
  "Min-Cost Max-Flow": "A network optimization method that finds the set of matches that maximizes the number of patients matched while minimizing total cost.",
};

const SAMPLE_P = [
  ["Maria Lopez", "Aetna", "English", "High", 0.8], ["Ahmed Khan", "Blue Cross", "Spanish", "Medium", 3.2],
  ["Grace Chen", "Aetna", "English", "Low", 5.1], ["Tom Reyes", "Cigna", "English", "Medium", 2.0],
  ["Priya Nair", "Blue Cross", "English", "High", 4.4], ["Luis Ortega", "Aetna", "Spanish", "Low", 1.5],
  ["Sara Novak", "Cigna", "Spanish", "High", 2.7], ["James Okoye", "Aetna", "English", "Medium", 6.0],
  ["Hana Sato", "Blue Cross", "English", "Low", 3.8], ["Dana Fisher", "Cigna", "English", "Medium", 1.2],
];
const SAMPLE_D = [
  ["Dr. Rivera", ["Aetna", "Blue Cross"], 3, "English, Spanish", 1.0], ["Dr. Patel", ["Aetna"], 2, "English", 4.8],
  ["Dr. Weiss", ["Blue Cross", "Cigna"], 2, "English, Spanish", 2.9], ["Dr. Brooks", ["Aetna", "Cigna"], 3, "English", 0.5],
];
const splitLangs = (s) => s.split(",").map((x) => x.trim()).filter(Boolean);
const mkP = (a, i) => ({ id: "P" + (i + 1), name: a[0], ins: a[1], lang: a[2], urg: a[3], loc: a[4] });
const mkD = (a, i) => ({ id: "D" + (i + 1), name: a[0], ins: a[1], slots: a[2], langs: splitLangs(a[3]), loc: a[4] });

const ok = (p, d) => d.ins.includes(p.ins) && d.langs.some((l) => l.toLowerCase() === p.lang.trim().toLowerCase());
const dist = (p, d) => Math.abs(p.loc - d.loc);
const cost = (p, d) => Math.round(40 + 20 * dist(p, d));
const num = (a, b) => a.id.localeCompare(b.id, undefined, { numeric: true });

function greedy(P, D) {
  const left = Object.fromEntries(D.map((d) => [d.id, d.slots])), m = {};
  [...P].sort((a, b) => URG[a.urg] - URG[b.urg] || num(a, b)).forEach((p) => {
    const c = D.filter((d) => ok(p, d) && left[d.id] > 0).sort((a, b) => dist(p, a) - dist(p, b))[0];
    if (c) { m[p.id] = c.id; left[c.id]--; }
  });
  return m;
}
function galeShapley(P, D) {
  const pref = Object.fromEntries(P.map((p) => [p.id, D.filter((d) => ok(p, d)).sort((a, b) => dist(p, a) - dist(p, b)).map((d) => d.id)]));
  const idx = Object.fromEntries(P.map((p) => [p.id, 0])), held = Object.fromEntries(D.map((d) => [d.id, []]));
  const pBy = Object.fromEntries(P.map((p) => [p.id, p])), dBy = Object.fromEntries(D.map((d) => [d.id, d]));
  const free = P.map((p) => p.id);
  while (free.length) {
    const pid = free.shift();
    if (idx[pid] >= pref[pid].length) continue;
    const d = dBy[pref[pid][idx[pid]++]];
    held[d.id].push(pid);
    if (held[d.id].length > d.slots) {
      held[d.id].sort((a, b) => URG[pBy[a].urg] * 1000 + dist(pBy[a], d) - (URG[pBy[b].urg] * 1000 + dist(pBy[b], d)));
      free.push(held[d.id].pop());
    }
  }
  const m = {};
  Object.entries(held).forEach(([d, ps]) => ps.forEach((p) => (m[p] = d)));
  return m;
}
function mcmf(P, D) {
  const n = P.length, k = D.length, N = n + k + 2, s = n + k, t = s + 1, E = [], g = Array.from({ length: N }, () => []);
  const add = (u, v, cap, c) => { g[u].push(E.length); E.push({ v, cap, c }); g[v].push(E.length); E.push({ v: u, cap: 0, c: -c }); };
  P.forEach((p, i) => { add(s, i, 1, 0); D.forEach((d, j) => ok(p, d) && add(i, n + j, 1, cost(p, d))); });
  D.forEach((d, j) => add(n + j, t, d.slots, 0));
  for (;;) {
    const dd = Array(N).fill(Infinity), pe = Array(N).fill(-1);
    dd[s] = 0;
    for (let r = 0; r < N; r++) {
      let ch = false;
      for (let u = 0; u < N; u++) if (dd[u] < Infinity) for (const e of g[u]) { const x = E[e]; if (x.cap > 0 && dd[u] + x.c < dd[x.v]) { dd[x.v] = dd[u] + x.c; pe[x.v] = e; ch = true; } }
      if (!ch) break;
    }
    if (dd[t] === Infinity) break;
    for (let v = t; v !== s; ) { const e = pe[v]; E[e].cap--; E[e ^ 1].cap++; v = E[e ^ 1].v; }
  }
  const m = {};
  P.forEach((p, i) => g[i].forEach((e) => { const x = E[e]; if (e % 2 === 0 && x.v >= n && x.v < s && x.cap === 0) m[p.id] = D[x.v - n].id; }));
  return m;
}

const css = `
.pm{--ink:#12263a;--muted:#4a5b6b;--line:#dfe5ea;--teal:#0e9488;--teal-d:#0b7a70;--mint:#d9f5ec;--mint-t:#0c5a4d;--head:#e6ebf0;
font:16px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:#fff;min-height:100vh;max-width:1040px;margin:0 auto}
.pm *{box-sizing:border-box}
.pm header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding:14px 28px 0;border-bottom:1px solid var(--line)}
.pm .brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:20px;padding-bottom:12px;color:var(--ink)}
.pm .brand svg{color:var(--teal)}
.pm nav button{background:none;border:0;border-bottom:3px solid transparent;padding:10px 14px 13px;font:inherit;color:var(--muted);cursor:pointer}
.pm nav button.on{color:var(--ink);font-weight:700;border-color:var(--teal)}
.pm main{padding:20px 28px 40px}
.pm .tags{display:flex;gap:12px;align-items:center;font-size:14px;color:var(--muted)}
.pm .chip{background:var(--mint);color:var(--mint-t);font-weight:700;padding:3px 12px;border-radius:99px}
.pm h1{font-size:32px;margin:20px 0 6px;letter-spacing:-.02em}
.pm .lead{color:var(--muted);margin:0 0 20px}
.pm .bar{display:flex;gap:10px;flex-wrap:wrap;border:1px solid var(--line);border-radius:12px;padding:12px 16px}
.pm .grow{flex:1}
.pm .btn{display:inline-flex;align-items:center;gap:8px;background:#fff;color:var(--teal-d);border:1.5px solid var(--teal);border-radius:9px;padding:9px 16px;font:inherit;font-weight:700;cursor:pointer}
.pm .btn:hover{background:var(--mint)}
.pm .btn.solid{background:var(--teal-d);color:#fff;border-color:var(--teal-d);padding:14px 34px;font-size:18px;border-radius:8px}
.pm .btn:disabled{opacity:.5;cursor:not-allowed}
.pm .grid{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:24px 0}
.pm .panel,.pm .card,.pm .all{border:1px solid var(--line);border-radius:12px;padding:16px 18px 10px;min-width:0}
.pm h2{display:flex;align-items:center;gap:10px;font-size:20px;margin:0 0 2px}
.pm h2 svg,.pm h3 svg{color:var(--teal)}
.pm .sub{color:var(--muted);font-size:14px;margin:0 0 10px}
.pm .scroll{overflow-x:auto}
.pm table{border-collapse:collapse;width:100%;font-size:14px}
.pm th{background:var(--head);text-align:left;padding:8px;font-size:13px;white-space:nowrap}
.pm td{padding:10px 8px;border-bottom:1px solid var(--line)}
.pm tr:last-child td{border-bottom:0}
.pm td:first-child{font-weight:700}
.pm .pill{padding:2px 12px;border-radius:7px;font-size:13px}
.pm .High{background:#fbd9d9;color:#9b1c1c}.pm .Medium{background:#fdf0c4;color:#7a5b00}.pm .Low{background:#d5f2e1;color:#17613a}
.pm .more{background:none;border:0;color:var(--teal-d);font:inherit;font-weight:600;cursor:pointer;padding:4px 0 8px}
.pm .run{text-align:center}
.pm .cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0}
.pm .card{padding:14px}
.pm h3{display:flex;align-items:center;gap:8px;margin:0 0 8px;font-size:18px}
.pm .big{background:var(--mint);color:var(--mint-t);font-weight:700;font-size:18px;text-align:center;border-radius:5px;padding:5px}
.pm .stats{display:flex;margin:10px 0;text-align:center;font-size:13px;color:var(--muted)}
.pm .stats div{flex:1}.pm .stats div+div{border-left:1px solid var(--line)}
.pm .stats b{display:block;color:var(--ink);font-size:20px}
.pm .card p{margin:0;font-size:13px;color:var(--muted)}
.pm .sel{display:flex;align-items:center;gap:14px;background:var(--mint);color:var(--mint-t);font-weight:700;border-radius:8px;padding:10px 14px}
.pm select,.pm input[type=text],.pm input[type=number]{font:inherit;padding:7px 10px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--ink);width:100%}
.pm .sel select{width:auto;min-width:200px;font-weight:500}
.pm .rows{border:1px solid var(--line);border-radius:10px;margin:10px 0 18px}
.pm .row{display:grid;grid-template-columns:140px 1.2fr 90px 110px 1.4fr;gap:10px;align-items:center;padding:10px 14px;font-size:14px}
.pm .row+.row{border-top:1px solid var(--line)}
.pm .why{color:var(--muted);font-size:13px}
.pm .tag{background:#d6e6fb;color:#173b6b;font-weight:700;padding:6px 10px;border-radius:5px}
.pm .diff{background:#fdf0c4;color:#7a5b00;font-weight:600;border-radius:4px;padding:1px 6px}
.pm .none{font-style:italic;color:var(--muted)}
.pm .empty{text-align:center;color:var(--muted);padding:50px 10px;border:1px dashed var(--line);border-radius:12px}
.pm .modal{position:fixed;inset:0;background:rgba(10,20,30,.5);display:grid;place-items:center;z-index:50;padding:16px}
.pm .dlg{background:#fff;border-radius:14px;padding:22px;width:min(440px,100%);max-height:92vh;overflow:auto}
.pm .dlg h2{margin-bottom:8px}
.pm label{display:block;font-weight:600;font-size:14px;margin:10px 0 4px}
.pm .checks{display:flex;gap:14px;flex-wrap:wrap}
.pm .checks label{display:flex;align-items:center;gap:6px;font-weight:500;margin:0}
.pm .checks input{width:auto}
.pm .acts{display:flex;justify-content:flex-end;gap:10px;margin-top:18px}
.pm .err{color:#9b1c1c;font-size:13px;margin:8px 0 0}
.pm button:focus-visible,.pm select:focus-visible,.pm input:focus-visible{outline:3px solid var(--teal);outline-offset:2px}
@media(max-width:760px){.pm .grid,.pm .cards{grid-template-columns:1fr}.pm .row{grid-template-columns:1fr 1fr}.pm .why{grid-column:1/-1}.pm main,.pm header{padding-left:16px;padding-right:16px}}
`;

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
  const [f, setF] = useState({ name: "", ins: INS[0], lang: "English", urg: "Medium", loc: "2.0" });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const save = () => {
    if (!f.name.trim() || !f.lang.trim()) return setErr("Enter a name and a language.");
    onSave({ name: f.name.trim(), ins: f.ins, lang: f.lang.trim(), urg: f.urg, loc: Math.max(0, parseFloat(f.loc) || 0) });
  };
  return (
    <div className="modal" onClick={onClose}><div className="dlg" onClick={(e) => e.stopPropagation()}>
      <h2>Add patient</h2>
      <label htmlFor="pn">Name</label><input id="pn" type="text" value={f.name} onChange={set("name")} placeholder="e.g. Maria Lopez" autoFocus />
      <label htmlFor="pi">Insurance</label><select id="pi" value={f.ins} onChange={set("ins")}>{INS.map((x) => <option key={x}>{x}</option>)}</select>
      <label htmlFor="pl">Language</label><input id="pl" type="text" value={f.lang} onChange={set("lang")} placeholder="e.g. Spanish" />
      <label htmlFor="pu">Urgency</label><select id="pu" value={f.urg} onChange={set("urg")}>{Object.keys(URG).map((x) => <option key={x}>{x}</option>)}</select>
      <label htmlFor="po">Location (miles from center)</label><input id="po" type="number" min="0" step="0.1" value={f.loc} onChange={set("loc")} />
      {err && <p className="err">{err}</p>}
      <div className="acts"><button className="btn" onClick={onClose}>Cancel</button><button className="btn solid" style={{ padding: "9px 18px", fontSize: 16 }} onClick={save}>Add patient</button></div>
    </div></div>
  );
}

function ProviderForm({ onSave, onClose }) {
  const [f, setF] = useState({ name: "", ins: ["Aetna"], langs: "English", slots: "2", loc: "2.0" });
  const [err, setErr] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const tog = (x) => setF({ ...f, ins: f.ins.includes(x) ? f.ins.filter((y) => y !== x) : [...f.ins, x] });
  const save = () => {
    if (!f.name.trim() || !f.ins.length || !splitLangs(f.langs).length) return setErr("Enter a name, at least one insurance and one language.");
    onSave({ name: f.name.trim(), ins: f.ins, slots: Math.max(1, parseInt(f.slots) || 1), langs: splitLangs(f.langs), loc: Math.max(0, parseFloat(f.loc) || 0) });
  };
  return (
    <div className="modal" onClick={onClose}><div className="dlg" onClick={(e) => e.stopPropagation()}>
      <h2>Add provider</h2>
      <label htmlFor="dn">Name</label><input id="dn" type="text" value={f.name} onChange={set("name")} placeholder="e.g. Dr. Rivera" autoFocus />
      <label>Accepted insurance</label>
      <div className="checks">{INS.map((x) => <label key={x}><input type="checkbox" checked={f.ins.includes(x)} onChange={() => tog(x)} />{x}</label>)}</div>
      <label htmlFor="dl">Languages (separate with commas)</label><input id="dl" type="text" value={f.langs} onChange={set("langs")} placeholder="e.g. English, Spanish" />
      <label htmlFor="ds">Open slots</label><input id="ds" type="number" min="1" value={f.slots} onChange={set("slots")} />
      <label htmlFor="do">Location (miles from center)</label><input id="do" type="number" min="0" step="0.1" value={f.loc} onChange={set("loc")} />
      {err && <p className="err">{err}</p>}
      <div className="acts"><button className="btn" onClick={onClose}>Cancel</button><button className="btn solid" style={{ padding: "9px 18px", fontSize: 16 }} onClick={save}>Add provider</button></div>
    </div></div>
  );
}

export default function PatientProviderMatcher() {
  const [tab, setTab] = useState("build");
  const [pat, setPat] = useState(SAMPLE_P.map(mkP));
  const [prov, setProv] = useState(SAMPLE_D.map(mkD));
  const [res, setRes] = useState(null);
  const [sel, setSel] = useState("P1");
  const [all, setAll] = useState({ p: false, d: false });
  const [dlg, setDlg] = useState(null);

  const pBy = Object.fromEntries(pat.map((p) => [p.id, p]));
  const dBy = Object.fromEntries(prov.map((d) => [d.id, d]));
  const dName = (id) => (id ? dBy[id].name : null);

  const run = () => {
    setRes({ Greedy: greedy(pat, prov), "Gale–Shapley": galeShapley(pat, prov), "Min-Cost Max-Flow": mcmf(pat, prov) });
    setSel(pat[0].id); setTab("compare"); window.scrollTo?.(0, 0);
  };
  const stats = (m) => {
    let c = 0, d = 0, n = 0;
    Object.entries(m).forEach(([p, dd]) => { c += cost(pBy[p], dBy[dd]); d += dist(pBy[p], dBy[dd]); n++; });
    return { n, c, avg: n ? d / n : 0 };
  };
  const why = (n, d) => !d ? "No provider with open capacity accepts this patient’s insurance and language."
    : n === "Greedy" ? "Assigned to the nearest available provider that accepts the patient’s insurance and language."
    : n === "Gale–Shapley" ? "A stable match: neither side would rather switch to another option that also prefers them."
    : "Part of the overall optimal set of matches that maximizes matches and minimizes total cost.";

  const shownP = all.p ? pat : pat.slice(0, 3), shownD = all.d ? prov : prov.slice(0, 3);
  const range = (a, k) => (all[k] ? `showing all ${a.length}` : `showing ${a[0]?.id}–${a[Math.min(2, a.length - 1)]?.id} of ${a.length}`);
  const p = pBy[sel] || pat[0];

  return (
    <div className="pm">
      <style>{css}</style>
      <header>
        <div className="brand"><Users size={32} />Patient–Provider Matcher</div>
        <nav>
          <button className={tab === "build" ? "on" : ""} onClick={() => setTab("build")}>Build Scenario</button>
          <button className={tab === "compare" ? "on" : ""} onClick={() => setTab("compare")}>Compare Results</button>
        </nav>
      </header>

      {tab === "build" && (
        <main>
          <Tags />
          <h1>Build a matching scenario</h1>
          <p className="lead"></p>          <div className="bar">
            <button className="btn" onClick={() => { setPat(SAMPLE_P.map(mkP)); setProv(SAMPLE_D.map(mkD)); setRes(null); }}><Database size={18} />Use sample data</button>
            <span className="grow" />
            <button className="btn" onClick={() => setDlg("p")}><Plus size={18} />Add patient</button>
            <button className="btn" onClick={() => setDlg("d")}><Plus size={18} />Add provider</button>
          </div>
          <div className="grid">
            <section className="panel">
              <h2><Users size={28} />Patients ({pat.length})</h2>
              <p className="sub">People seeking a provider{pat.length ? ` (${range(pat, "p")})` : ""}</p>
              {pat.length ? <Table head={["ID", "Name", "Insurance", "Language", "Urgency", "Location"]} rows={shownP.map((x) => (
                <tr key={x.id}><td>{x.id}</td><td>{x.name}</td><td>{x.ins}</td><td>{x.lang}</td><td><span className={`pill ${x.urg}`}>{x.urg}</span></td><td>{x.loc.toFixed(1)} mi</td></tr>))} />
                : <p className="none">No patients yet. Add one or use sample data.</p>}
              {pat.length > 3 && <button className="more" onClick={() => setAll({ ...all, p: !all.p })}>{all.p ? "Show fewer" : "Show all patients"}</button>}
            </section>
            <section className="panel">
              <h2><User size={28} />Providers ({prov.length})</h2>
              <p className="sub">Available providers{prov.length ? ` (${range(prov, "d")})` : ""}</p>
              {prov.length ? <Table head={["ID", "Name", "Accepted insurance", "Slots", "Languages", "Location"]} rows={shownD.map((x) => (
                <tr key={x.id}><td>{x.id}</td><td>{x.name}</td><td>{x.ins.join(", ")}</td><td>{x.slots}</td><td>{x.langs.join(", ")}</td><td>{x.loc.toFixed(1)} mi</td></tr>))} />
                : <p className="none">No providers yet. Add one or use sample data.</p>}
              {prov.length > 3 && <button className="more" onClick={() => setAll({ ...all, d: !all.d })}>{all.d ? "Show fewer" : "Show all providers"}</button>}
            </section>
          </div>
          <div className="run"><button className="btn solid" disabled={!pat.length || !prov.length} onClick={run}><Play size={22} />Run all 3 algorithms</button></div>
        </main>
      )}

      {tab === "compare" && (
        <main>
          <Tags />
          <h1>Compare matching results</h1>
          {!res ? (
            <div className="empty">No results yet. Build a scenario and run the algorithms.<br /><br /><button className="btn" onClick={() => setTab("build")}>Go to Build Scenario</button></div>
          ) : (<>
            <p className="lead">Results from three matching algorithms on the current scenario ({pat.length} patients, {prov.length} providers).</p>
            <div className="cards">
              {NAMES.map((n) => { const s = stats(res[n]), Ic = ICON[n]; return (
                <div className="card" key={n}>
                  <h3><Ic size={24} />{n}</h3>
                  <div className="big">{s.n} / {pat.length} matched</div>
                  <div className="stats"><div>Total cost<b>${s.c}</b></div><div>Avg. distance<b>{s.avg.toFixed(1)} mi</b></div></div>
                  <p>{DESC[n]}</p>
                </div>); })}
            </div>
            <div className="sel">
              <label htmlFor="sp" style={{ margin: 0 }}>Selected patient:</label>
              <select id="sp" value={p.id} onChange={(e) => setSel(e.target.value)}>{pat.map((x) => <option key={x.id} value={x.id}>{x.id} – {x.name}</option>)}</select>
            </div>
            <div className="rows">
              {NAMES.map((n) => { const did = res[n][p.id], d = dBy[did]; return (
                <div className="row" key={n}>
                  <span className="tag">{n}</span>
                  <b>{p.name} → {d ? `${d.name} (${did})` : "—"}</b>
                  <span>Cost: <b>{d ? `$${cost(p, d)}` : "—"}</b></span>
                  <span>Distance: <b>{d ? `${dist(p, d).toFixed(1)} mi` : "—"}</b></span>
                  <span className="why">{why(n, d)}</span>
                </div>); })}
            </div>
            <section className="all">
              <h2><ListChecks size={24} />All assignments ({pat.length} patients)</h2>
              <Table head={["Patient", ...NAMES]} rows={pat.map((q) => {
                const v = NAMES.map((n) => res[n][q.id]), differ = new Set(v).size > 1;
                return (<tr key={q.id}><td>{q.id} – {q.name}</td>{v.map((x, i) => <td key={i}>{x ? <span className={differ ? "diff" : ""}>{dName(x)}</span> : <span className="none">Unmatched</span>}</td>)}</tr>);
              })} />
              <p className="sub" style={{ marginTop: 10 }}>Highlighted cells show where the algorithms disagree.</p>
            </section>
          </>)}
        </main>
      )}

      {dlg === "p" && <PatientForm onClose={() => setDlg(null)} onSave={(x) => { setPat([...pat, { ...x, id: "P" + (pat.length + 1) }]); setRes(null); setDlg(null); }} />}
      {dlg === "d" && <ProviderForm onClose={() => setDlg(null)} onSave={(x) => { setProv([...prov, { ...x, id: "D" + (prov.length + 1) }]); setRes(null); setDlg(null); }} />}
    </div>
  );
}
