#!/usr/bin/env python3
"""Tables for C5 in docs/rounds-study.md: the best scenario as one fresh run (DeepSeek alone, compile gate on every
draft, test output as feedback, up to 4 rounds, no keep-best), next to the stored solo rows (rounds-study for the 12
harder tasks, rounds-small for the 29 small tasks). Recounts from the result files.
Usage: python3 results/whole-scenario/table.py [--diffs DIR] (diffs of every task-run first solved in round 3 or 4)."""
import argparse
import glob
import json
import os
import re
import sys
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402
from rounds_study import write_diff  # noqa: E402

GROUPS = {"harder": ("joined", "joined2"), "small": ("small",)}
NS = (1, 2, 3, 4)


def read(path):
    with open(path) as f:
        return json.load(f)


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def load():
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-whole-scenario-*.json"))):
        m = re.search(r"(\d{8}-\d{6})-whole-scenario-(joined2?|small)-s(\d)\.json$", path)
        runs[("whole", m[2], m[3])] = {**read(path), "end": m[1]}
    for path in sorted(glob.glob(os.path.join(RESULTS, "rounds-study", "2*-rounds-solo-joined*-s*.json"))):
        m = re.search(r"-rounds-solo-(joined2?)-s(\d)\.json$", path)
        runs[("stored", m[1], m[2])] = read(path)
    for path in sorted(glob.glob(os.path.join(RESULTS, "rounds-small", "2*-rounds-small-solo-s*.json"))):
        m = re.search(r"-rounds-small-solo-s(\d)\.json$", path)
        runs[("stored", "small", m[1])] = read(path)
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diffs", metavar="DIR")
    args = ap.parse_args()
    runs = load()
    names = {"stored": "stored solo (replayed 1-2, live 3-4, no gate)", "whole": "whole scenario (fresh, gate)"}
    for group, sets in GROUPS.items():
        n_tasks = len({r["id"] for (a, s, _), run in runs.items() if a == "stored" and s in sets
                       for r in run["results"]})
        print(f"\n### {group} tasks ({n_tasks})\n")
        print("| setup | seed | " + " | ".join(f"solved N={n}" for n in NS) + " | quality N=4 | min total | "
              "min per solved N=4 | attempts gated | gate fix turns |\n|---|---|" + "---|" * (len(NS) + 5))
        for arm, name in names.items():
            rows = []
            for seed in sorted({k[2] for k in runs if k[0] == arm and k[1] in sets}):
                rs = [r for s in sets for r in runs.get((arm, s, seed), {}).get("results", [])]
                if len(rs) != n_tasks:
                    print(f"| {name} | {seed} | incomplete: {len(rs)} task-runs |")
                    continue
                solved = {n: sum(1 for r in rs if solved_round(r) and solved_round(r) <= n) for n in NS}
                q = mean(max(pm.test_fraction(a) for a in r["attempts"][:4]) for r in rs)
                minutes = sum(a["seconds"] for r in rs for a in r["attempts"]) / 60
                fb = [a.get("feedback", []) for r in rs for a in r["attempts"]]
                gated = sum(1 for f in fb if any(not c["ok"] for c in f))
                turns = sum(sum(1 for c in f if not c["ok"]) for f in fb)
                rows.append((solved, q, minutes))
                gc = (f"{gated} of {len(fb)}", str(turns)) if arm == "whole" else ("—", "—")
                print(f"| {name} | {seed} | " + " | ".join(str(solved[n]) for n in NS) + f" | {q:.3f} | {minutes:.0f} | "
                      + (f"{minutes / solved[4]:.1f}" if solved[4] else "—") + f" | {gc[0]} | {gc[1]} |")
            if len(rows) > 1:
                tot = sum(s[4] for s, _, _ in rows)
                print(f"| {name} | mean | " + " | ".join(f"{mean(s[n] for s, _, _ in rows):.1f}" for n in NS)
                      + f" | {mean(q for _, q, _ in rows):.3f} | {mean(m for *_, m in rows):.0f} | "
                      + (f"{sum(m for *_, m in rows) / tot:.1f}" if tot else "—") + " | | |")
    if args.diffs:
        for (arm, s, seed), run in sorted(runs.items()):
            for r in run["results"] if arm == "whole" else []:
                rnd = solved_round(r)
                if rnd and rnd >= 3:
                    write_diff(args.diffs, f"{s}-whole", seed, r, rnd)
        print(f"\ndiffs written to {args.diffs}")
    print()
    for (arm, s, seed), run in sorted(runs.items()):
        if arm == "whole":
            meta = run["meta"]
            rejected = sum(1 for r in run["results"] for a in r["attempts"] if a["output"].startswith("server rejected"))
            print(f"- {s} s{seed}: {meta['started']} to {run['end']}; python3 {meta['tools'].get('python3')}; kotlinc "
                  f"{meta['tools'].get('kotlinc')}; rejected {rejected}; resumed {len(meta.get('resumed', []))}")


if __name__ == "__main__":
    main()
