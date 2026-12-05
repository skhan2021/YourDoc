"""
Prints the toy example step by step as Markdown tables, ready to paste
into report section 5 (verification with toy examples).

Run from the backend folder:
    python scripts/run_toy.py
    python scripts/run_toy.py path/to/other_dataset.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from matcher import MatchingInstance, parse_instance  # noqa: E402
from matcher.algorithms import ALGORITHMS  # noqa: E402
from matcher.metrics import summarize  # noqa: E402
from matcher.preferences import patient_preference_list, provider_key  # noqa: E402
from matcher.stability import find_blocking_pairs  # noqa: E402


def table(headers: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def main(path: Path) -> None:
    data = json.loads(path.read_text())
    patients, providers = parse_instance(data)
    inst = MatchingInstance(patients, providers)

    print(f"## Toy example ({len(patients)} patients, {len(providers)} providers)\n")
    print(f"Cost = price + {inst.params.alpha} x miles + {inst.params.beta} if no shared language\n")

    print("### Inputs\n")
    print(table(["Patient", "Insurance", "Language", "Urgency"],
                [[p.id, p.insurance, p.language, p.urgency] for p in patients]))
    print()
    print(table(["Provider", "Accepts", "Languages", "Capacity"],
                [[d.id, ", ".join(d.accepts), ", ".join(d.languages), d.capacity] for d in providers]))

    print("\n### Cost of each eligible pair ($)\n")
    rows = []
    for p in patients:
        rows.append([p.id] + [f"{inst.edges[p.id][d.id].cost:.2f}" if d.id in inst.edges[p.id] else "-"
                              for d in providers])
    print(table(["Patient"] + [d.id for d in providers], rows))

    print("\n### Preference lists\n")
    print(table(["Patient", "Providers, best first"],
                [[p.id, " > ".join(patient_preference_list(inst, p.id)) or "(none)"] for p in patients]))
    print()
    prov_rows = []
    for d in providers:
        eligible = [p.id for p in patients if d.id in inst.edges[p.id]]
        eligible.sort(key=lambda pid: provider_key(inst, d.id, pid), reverse=True)
        prov_rows.append([d.id, " > ".join(eligible) or "(none)"])
    print(table(["Provider", "Patients, best first (urgency, then distance)"], prov_rows))

    for name, fn in ALGORITHMS.items():
        try:
            result = fn(inst, trace=True)
        except NotImplementedError:
            print(f"\n### {name}: not implemented yet")
            continue
        print(f"\n### {name}: step by step\n")
        # Columns = every field any step logged, "step" first, so this works
        # for whatever trace format an algorithm records.
        keys = ["step"]
        for t in result.trace:
            keys += [k for k in t if k not in keys]
        print(table(keys, [[t.get(k, "") for k in keys] for t in result.trace]))
        print("\nFinal matching: " + ", ".join(f"{a.patient}->{a.provider}" for a in result.assignments)
              + (f"; unmatched: {', '.join(result.unmatched)}" if result.unmatched else ""))
        blocking = find_blocking_pairs(inst, result)
        print("Blocking pairs: " + ("none (stable)" if not blocking else
                                    "; ".join(f"({b['patient']}, {b['provider']}) {b['reason']}" for b in blocking)))
        m = summarize(inst, result)
        print(f"Total cost ${m['total_cost']}, average distance {m['avg_distance_mi']} mi, "
              f"matched {m['matched']}/{m['patients']}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else BACKEND / "data" / "sample_small.json")
