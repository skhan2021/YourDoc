#After running benchmark.py, run this from backend/:  python -m scripts.plots
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

CHARTS = {
    "runtime_ms": "Runtime (ms)",
    "match_rate": "Match rate",
    "avg_cost": "Average cost",
    "avg_distance_mi": "Average distance (miles)",
    "max_cost": "Worst-off matched patient (cost)",
    "urgent_match_rate": "Match rate, urgency 3 patients",
    "blocking_pairs": "Blocking pairs (stability)"
}

#plot time
def main():
    with open("benchmark.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    out = Path("charts")
    out.mkdir(exist_ok=True)

    for key, label in CHARTS.items():
        series = defaultdict(lambda: defaultdict(list))
        for row in rows:
            if row[key]:  #blank when nobody was matched
                series[row["algorithm"]][int(row["n_patients"])].append(float(row[key]))
        fig, ax = plt.subplots(figsize=(6, 4))
        #different markers/styles for lines
        for (name, by_n), style in zip(series.items(), ["o-", "s--", "^:"]):
            xs = sorted(by_n)
            ax.plot(xs, [median(by_n[x]) for x in xs], style, label=name)
        if key == "runtime_ms":
            ax.set_yscale("log")
        ax.set_xlabel("Number of patients")
        ax.set_ylabel(label)
        ax.set_title(f"{label}, median across seeds")
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / f"{key}.png", dpi=200)
        plt.close(fig)


if __name__ == "__main__":
    main()