"""Run from backend/:  python -m scripts.benchmark
Writes benchmark.csv (one row per algorithm, size and seed).
"""
import csv

from data.generator import generate
from matcher.algorithms.gale_shapley import gale_shapley
from matcher.algorithms.greedy import greedy_match
from matcher.algorithms.min_cost_flow import min_cost_flow
from matcher.cost import CostParams, MatchingInstance
from matcher.metrics import summarize
from matcher.models import parse_instance


ALGORITHMS = [greedy_match, gale_shapley, min_cost_flow]

SIZES = [50, 100, 200, 400, 800]
SEEDS = range(5)


def main():
    rows = []
    for n in SIZES:
        for seed in SEEDS:
            #average ccapacity is 5, so ther is 0.9 slots per patient
            data = generate(n, round(n * 0.18), seed)
            patients, providers = parse_instance(data)

            instance = MatchingInstance(patients, providers, CostParams())
            for algorithm in ALGORITHMS:
                result = algorithm(instance)
                rows.append({"n_patients": n, "seed": seed, "algorithm": result.algorithm, **summarize(instance, result)})
        #write it into csv
        print(f"done n={n}")
    with open("benchmark.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()