#!/usr/bin/env python3
"""Tables for A2 (docs/rounds-study.md): rounds 3-4 see only the visible half of the tests. Recounts from the result
files here, the rounds study's result files (all tests as feedback) and stack/eval/visible-split.json.
Usage: python3 results/rounds-visible/table.py"""
import glob
import json
import os
import re
import sys
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "stack", "scripts"))
import pair_matrix as pm  # noqa: E402

SETUPS = {"solo": "DeepSeek alone", "rq8": "DS + Qwen3.8 review"}
NS = (2, 3, 4)
with open(os.path.join(ROOT, "stack", "eval", "visible-split.json")) as f:
    SPLIT = json.load(f)


def load(directory, pattern):
    runs = {}
    for path in sorted(glob.glob(os.path.join(directory, "2*.json"))):
        m = re.search(pattern, os.path.basename(path))
        if m:
            with open(path) as f:
                for r in json.load(f)["results"]:
                    runs.setdefault((m["setup"], m["seed"]), {})[r["id"]] = r
    return runs


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def half_fraction(a, task, half):
    if a["passed"]:
        return 1.0
    names = SPLIT[task][half]
    tests = a.get("tests") or {}
    return sum(tests.get(n, False) for n in names) / len(names)


def best(r, n, fn):
    return max(fn(a) for a in r["attempts"][:n])


def main():
    vis = load(HERE, r"rounds-visible-(?P<setup>solo|rq8)-joined2?-s(?P<seed>\d)\.json$")
    full = load(os.path.join(ROOT, "results", "rounds-study"), r"rounds-(?P<setup>solo|rq8)-joined2?-s(?P<seed>\d)\.json$")
    print("Per seed, 12 tasks. Quality: share of the tests passed by the best attempt so far (all tests, then the "
          "held-out half alone, then the visible half alone):\n")
    print("| setup | seed | solved N=2 | N=3 | N=4 | quality all N=2 | N=4 | held-out N=2 | N=4 | visible N=2 | N=4 "
          "| stopped: visible half passed |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for setup in SETUPS:
        rows = []
        for (s, seed), rs in sorted(vis.items()):
            if s != setup:
                continue
            solved = {n: sum((solved_round(r) or 99) <= n for r in rs.values()) for n in NS}
            q = {n: mean(best(r, n, pm.test_fraction) for r in rs.values()) for n in (2, 4)}
            ho = {n: mean(best(r, n, lambda a, t=t: half_fraction(a, t, "heldout")) for t, r in rs.items()) for n in (2, 4)}
            vi = {n: mean(best(r, n, lambda a, t=t: half_fraction(a, t, "visible")) for t, r in rs.items()) for n in (2, 4)}
            stopped = sum(1 for r in rs.values() if any(a.get("visible_passed") for a in r["attempts"]))
            rows.append((solved, q, ho, vi))
            print(f"| {SETUPS[setup]} | {seed} | {solved[2]} | {solved[3]} | {solved[4]} | {q[2]:.3f} | {q[4]:.3f} | "
                  f"{ho[2]:.3f} | {ho[4]:.3f} | {vi[2]:.3f} | {vi[4]:.3f} | {stopped} |")
        if len(rows) > 1:
            print(f"| {SETUPS[setup]} | mean | " + " | ".join(f"{mean(x[0][n] for x in rows):.1f}" for n in NS) + " | "
                  + " | ".join(f"{mean(x[i][n] for x in rows):.3f}" for i in (1, 2, 3) for n in (2, 4)) + " | |")

    print("\nThe solves of rounds 3-4 in the rounds study (all tests as feedback), and whether they happen with "
          "the visible half only:\n")
    print("| setup | seed | task | rounds study: solved in round | visible half only: solved in round | "
          "held-out N=2 -> N=4 |\n|---|---|---|---|---|---|")
    kept = total = 0
    for (setup, seed), rs in sorted(full.items()):
        for t, r in sorted(rs.items()):
            rnd = solved_round(r)
            if rnd is None or rnd <= 2:
                continue
            total += 1
            v = vis.get((setup, seed), {}).get(t)
            vr = solved_round(v) if v else None
            kept += vr is not None
            ho = (f"{best(v, 2, lambda a: half_fraction(a, t, 'heldout')):.2f} -> "
                  f"{best(v, 4, lambda a: half_fraction(a, t, 'heldout')):.2f}") if v else "—"
            print(f"| {SETUPS[setup]} | {seed} | {t} | {rnd} | {vr or '—'} | {ho} |")
    print(f"\nStill solved with the visible half only: {kept} of {total}.")

    print("\nTask-runs not solved after round 2: held-out and visible share, round 2 -> round 4 (best so far):\n")
    print("| setup | seed | task | held-out | visible | solved |\n|---|---|---|---|---|---|")
    for (setup, seed), rs in sorted(vis.items()):
        for t, r in sorted(rs.items()):
            if (solved_round(r) or 99) <= 2:
                continue
            h = [best(r, n, lambda a: half_fraction(a, t, "heldout")) for n in (2, 4)]
            v = [best(r, n, lambda a: half_fraction(a, t, "visible")) for n in (2, 4)]
            print(f"| {SETUPS[setup]} | {seed} | {t} | {h[0]:.2f} -> {h[1]:.2f} | {v[0]:.2f} -> {v[1]:.2f} | "
                  f"{solved_round(r) or '—'} |")


if __name__ == "__main__":
    main()
