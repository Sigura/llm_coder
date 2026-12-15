#!/usr/bin/env python3
"""Tables for C4 in docs/rounds-study.md: the stored 4-round runs on the 12 harder tasks (seeds 1-4; 3-4 from results/rounds-seeds34) continued to 6
rounds with the same settings (--keep-best). Recounts from the result files.
Usage: python3 results/six-rounds/table.py [--diffs DIR] (diffs of every task-run first solved in round 5 or 6)."""
import argparse
import glob
import json
import os
import re
import sys
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402
from rounds_study import write_diff  # noqa: E402

SETUPS = {"solo": "DeepSeek alone", "rq8": "DS + Qwen3.8 review"}
NS = range(1, 7)


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diffs", metavar="DIR")
    args = ap.parse_args()
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-six-rounds-*.json"))):
        m = re.search(r"(\d{8}-\d{6})-six-rounds-(solo|rq8)-(joined2?)-s(\d)\.json$", path)
        with open(path) as f:
            runs[(m[2], m[3], m[4])] = {**json.load(f), "end": m[1]}
    print("Solved of 12 by round N (rounds 1-4 replayed from the stored runs, 5-6 live), quality N, and minutes per "
          "solved task if the run stopped at N (minutes of rounds 1..N):\n")
    print("| setup | seed | " + " | ".join(f"solved N={n}" for n in NS) + " | quality N=4 | quality N=6 | "
          + " | ".join(f"min/solved N={n}" for n in NS) + " |\n|---|---|" + "---|" * (2 * len(NS) + 2))
    for setup, name in SETUPS.items():
        rows = []
        for seed in ("1", "2", "3", "4"):
            rs = [r for s in ("joined", "joined2") for r in runs.get((setup, s, seed), {}).get("results", [])]
            if len(rs) != 12:
                if rs or any(k[0] == setup for k in runs):
                    print(f"| {name} | {seed} | incomplete: {len(rs)} task-runs |")
                continue
            solved = {n: sum(1 for r in rs if solved_round(r) and solved_round(r) <= n) for n in NS}
            q = {n: mean(max(pm.test_fraction(a) for a in r["attempts"][:n]) for r in rs) for n in (4, 6)}
            mins = {n: sum(a["seconds"] for r in rs for a in r["attempts"][:n]) / 60 for n in NS}
            rows.append((solved, q, mins))
            print(f"| {name} | {seed} | " + " | ".join(str(solved[n]) for n in NS) + f" | {q[4]:.3f} | {q[6]:.3f} | "
                  + " | ".join(f"{mins[n] / solved[n]:.1f}" if solved[n] else "—" for n in NS) + " |")
        if len(rows) > 1:
            print(f"| {name} | mean | " + " | ".join(f"{mean(s[n] for s, _, _ in rows):.1f}" for n in NS)
                  + f" | {mean(q[4] for _, q, _ in rows):.3f} | {mean(q[6] for _, q, _ in rows):.3f} | "
                  + " | ".join(f"{sum(m[n] for *_, m in rows) / sum(s[n] for s, _, _ in rows):.1f}" for n in NS) + " |")
    print("\nTask-runs that reached round 5 (unsolved after 4): round solved, hidden tests passed per round:\n")
    print("| setup | set | seed | task | solved in | tests passed, rounds 1-6 |\n|---|---|---|---|---|---|")
    for (setup, s, seed), run in sorted(runs.items()):
        for r in run["results"]:
            if len(r["attempts"]) < 5:
                continue
            rnd = solved_round(r)
            fr = " / ".join(f"{pm.test_fraction(a):.2f}" for a in r["attempts"])
            print(f"| {setup} | {s} | {seed} | {r['id']} | {rnd or '—'} | {fr} |")
            if args.diffs and rnd and rnd >= 5:
                write_diff(args.diffs, f"{s}-{setup}", seed, r, rnd)
    for (setup, s, seed), run in sorted(runs.items()):
        meta = run["meta"]
        live = [a for r in run["results"] for a in r["attempts"][4:]]
        print(f"- {setup} {s} s{seed}: {meta['started']} to {run['end']}; live rounds {len(live)}; "
              f"python3 {meta.get('tools', {}).get('python3')}; resumed {len(meta.get('resumed', []))}")


if __name__ == "__main__":
    main()
