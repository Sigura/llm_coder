#!/usr/bin/env python3
"""Tables for B2 (docs/rounds-study.md): DeepSeek alone for rounds 1-2 (replayed), Qwen3.8 reviews only after a failed
round (rounds 3-4), against the stored four-round runs of DeepSeek alone and of DS + Qwen3.8 review.
Recounts everything from the result files. Usage: python3 results/review-on-failure/table.py [--diffs DIR]
(--diffs writes the diff of every task-run first solved in round 3 or 4, for the test fitting check)."""
import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime
from math import comb
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402
from rounds_study import write_diff  # noqa: E402

LABEL = re.compile(r"^(?P<end>\d{8}-\d{6})-review-on-failure-(?P<set>joined2?|small)-s(?P<seed>\d)-r(?P<k>\d)\.json$")
GROUPS = {"harder": ("joined", "joined2"), "small": ("small",)}
ARMS = {"solo": "DeepSeek alone, 4 rounds (stored)", "rq8": "DS + Qwen3.8 review, 4 rounds (stored)",
        "r1": "review on failure, sample 1", "r2": "review on failure, sample 2"}
NS = (2, 3, 4)


def read(path):
    with open(path) as f:
        return json.load(f)


def load():
    """{(arm, set, seed): {"results": [...], "meta": ..., "end": ...}}"""
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-review-on-failure-*.json"))):
        m = LABEL.match(os.path.basename(path))
        if m:
            runs[(f"r{m['k']}", m["set"], m["seed"])] = {**read(path), "end": m["end"]}
    for path in sorted(glob.glob(os.path.join(RESULTS, "rounds-study", "2*-rounds-*-joined*-s*.json"))):
        m = re.search(r"(\d{8}-\d{6})-rounds-(solo|rq8)-(joined2?)-s(\d)\.json$", path)
        if m:
            runs[(m[2], m[3], m[4])] = {**read(path), "end": m[1]}
    for path in sorted(glob.glob(os.path.join(RESULTS, "rounds-small", "2*-rounds-small-*-s*.json"))):
        m = re.search(r"(\d{8}-\d{6})-rounds-small-(solo|rq8)-s(\d)\.json$", path)
        if m:
            runs[(m[2], "small", m[3])] = {**read(path), "end": m[1]}
    return runs


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def quality(r, n):
    return max(pm.test_fraction(a) for a in r["attempts"][:n])


def group_runs(runs, arm, group):
    """{seed: [task-run results of every set in the group]}"""
    out = {}
    for (a, s, seed), run in runs.items():
        if a == arm and s in GROUPS[group]:
            out.setdefault(seed, []).extend({**r, "id": f"{s}/{r['id']}"} for r in run["results"])
    return out


def review_seconds(r):
    return sum(a.get("review_after_tests", {}).get("seconds", 0) for a in r["attempts"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diffs", metavar="DIR")
    args = ap.parse_args()
    runs = load()
    for group, sets in GROUPS.items():
        n_tasks = len({r["id"] for (a, s, _), run in runs.items() if a == "solo" and s in sets for r in run["results"]})
        print(f"\n### {group} tasks ({n_tasks})\n\nPer seed and sample (solved of {n_tasks}; quality = mean share of "
              "hidden tests passed by the best round so far; minutes over all rounds, 1-2 included):\n")
        print("| setup | seed | solved N=2 | solved N=3 | solved N=4 | quality N=4 | task-runs reviewed "
              "| reviewer min | min total | min per solved N=4 |\n|---|---|---|---|---|---|---|---|---|---|")
        for arm, name in ARMS.items():
            rows = []
            for seed, rs in sorted(group_runs(runs, arm, group).items()):
                if len(rs) != n_tasks:
                    print(f"| {name} | {seed} | incomplete: {len(rs)} task-runs | | | | | | | |")
                    continue
                solved = {n: sum(solved_round(r) is not None and solved_round(r) <= n for r in rs) for n in NS}
                q = mean(quality(r, 4) for r in rs)
                reviewed = sum(1 for r in rs if any("review_after_tests" in a for a in r["attempts"]))
                rev_min = sum(review_seconds(r) for r in rs) / 60
                minutes = sum(a["seconds"] for r in rs for a in r["attempts"]) / 60
                rows.append((solved, q, reviewed, rev_min, minutes))
                per = f"{minutes / solved[4]:.1f}" if solved[4] else "—"
                rv = f"{reviewed}" if arm.startswith("r") and arm != "rq8" else "—"
                rm = f"{rev_min:.1f}" if arm.startswith("r") and arm != "rq8" else "—"
                print(f"| {name} | {seed} | " + " | ".join(str(solved[n]) for n in NS)
                      + f" | {q:.3f} | {rv} | {rm} | {minutes:.0f} | {per} |")
            if len(rows) > 1:
                tot_solved = sum(s[4] for s, *_ in rows)
                print(f"| {name} | mean | " + " | ".join(f"{mean(s[n] for s, *_ in rows):.1f}" for n in NS)
                      + f" | {mean(q for _, q, *_ in rows):.3f} | | | {mean(m for *_, m in rows):.0f} | "
                      + (f"{sum(m for *_, m in rows) / tot_solved:.1f}" if tot_solved else "—") + " |")

        print(f"\nPaired gain of review on failure (both samples) over each stored setup, {group} tasks (sum over "
              "tasks of the difference in solve rate over seeds and samples; 95% bootstrap interval over tasks; "
              "* = excludes 0):\n")
        print("| N | solved: on-failure - solo | solved: on-failure - review | quality N: on-failure - solo "
              "| quality N: on-failure - review |\n|---|---|---|---|---|")
        for n in (3, 4):
            rate, qual = {}, {}
            for arm in ARMS:
                per = list(group_runs(runs, arm, group).values())
                if arm in ("r1", "r2"):
                    arm = "of"
                for rs in per:
                    for r in rs:
                        rnd = solved_round(r)
                        rate.setdefault(arm, {}).setdefault(r["id"], []).append(rnd is not None and rnd <= n)
                        qual.setdefault(arm, {}).setdefault(r["id"], []).append(quality(r, n))
            if {"of", "solo", "rq8"} <= set(rate):
                rm = {a: {t: mean(v) for t, v in d.items()} for a, d in rate.items()}
                qm = {a: {t: mean(v) for t, v in d.items()} for a, d in qual.items()}
                print(f"| {n} | {pm.ci_cell(pm.paired_ci(rm['of'], rm['solo']))} | "
                      f"{pm.ci_cell(pm.paired_ci(rm['of'], rm['rq8']))} | "
                      f"{pm.ci_cell(pm.paired_ci(qm['of'], qm['solo']))} | "
                      f"{pm.ci_cell(pm.paired_ci(qm['of'], qm['rq8']))} |")

    print("\nTask-runs that reached a live round: round first solved per sample (— = not in 4 rounds):\n")
    print("| set | seed | task | sample 1 | sample 2 | stored solo | stored review |\n|---|---|---|---|---|---|---|")
    keys = sorted({(s, seed) for (a, s, seed) in runs if a in ("r1", "r2")})
    for s, seed in keys:
        for r in runs.get(("r1", s, seed), {}).get("results", []):
            if len(r["attempts"]) < 3:
                continue
            cells = []
            for arm in ("r1", "r2", "solo", "rq8"):
                other = next((x for x in runs.get((arm, s, seed), {}).get("results", []) if x["id"] == r["id"]), None)
                rnd = solved_round(other) if other else None
                cells.append("?" if other is None else ("—" if rnd is None else str(rnd)))
            print(f"| {s} | {seed} | {r['id']} | " + " | ".join(cells) + " |")

    print("\nThe same task-runs (same rounds 1-2), solved in rounds 3-4: pairs (both / neither / only first / only "
          "second; two-sided sign test on the discordant pairs):\n")
    print("| tasks | comparison | task-runs | both | neither | only first | only second | sign test p |"
          "\n|---|---|---|---|---|---|---|---|")
    for group, sets in GROUPS.items():
        live = [(s, seed, r["id"]) for (a, s, seed), run in sorted(runs.items()) if a == "r1" and s in sets
                for r in run["results"] if len(r["attempts"]) >= 3]

        def won(arm, key):
            s, seed, task = key
            r = next(x for x in runs[(arm, s, seed)]["results"] if x["id"] == task)
            return solved_round(r) is not None and solved_round(r) <= 4

        for name, x, y in (("on failure 1 vs stored solo", "r1", "solo"), ("on failure 2 vs stored solo", "r2", "solo"),
                           ("on failure 1 vs on failure 2 (noise)", "r1", "r2")):
            a, b = [won(x, k) for k in live], [won(y, k) for k in live]
            both = sum(p and q for p, q in zip(a, b))
            neither = sum(not p and not q for p, q in zip(a, b))
            oa, ob = sum(p and not q for p, q in zip(a, b)), sum(q and not p for p, q in zip(a, b))
            n, k = oa + ob, min(oa, ob)
            p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
            print(f"| {group} | {name} | {len(live)} | {both} | {neither} | {oa} | {ob} | {p:.2f} |")

    if args.diffs:
        for (arm, s, seed), run in sorted(runs.items()):
            if arm not in ("r1", "r2"):
                continue
            for r in run["results"]:
                rnd = solved_round(r)
                if rnd and rnd >= 3:
                    write_diff(args.diffs, f"{s}-{arm}", seed, r, rnd)
        print(f"\ndiffs written to {args.diffs}")

    print("\nRuns: start, end, tool versions, rejected requests, DeepSeek load while the run lasted:\n")
    load_rows = []
    tsv = os.path.join(HERE, "server-load.tsv")
    if os.path.exists(tsv):
        with open(tsv) as f:
            next(f)
            for line in f:
                t, run_, que = line.rstrip("\n").split("\t")
                load_rows.append((datetime.strptime(t, "%Y-%m-%d %H:%M:%S"), run_, que))
    for (arm, s, seed), run in sorted(runs.items()):
        if arm not in ("r1", "r2"):
            continue
        meta = run["meta"]
        start = datetime.strptime(meta["started"], "%Y-%m-%d %H:%M:%S")
        end = datetime.strptime(run["end"], "%Y%m%d-%H%M%S")
        during = [(r, q) for t, r, q in load_rows if start <= t <= end and r != "NA"]
        busy = sum(1 for r, q in during if float(r) > 1 or float(q) > 0)
        rejected = sum(1 for r in run["results"] for a in r["attempts"] if a["output"].startswith("server rejected"))
        tools = meta.get("tools", {})
        print(f"- {s} s{seed} {arm}: {start:%m-%d %H:%M} to {end:%m-%d %H:%M}; python3 {tools.get('python3')}; "
              f"kotlinc {tools.get('kotlinc')}; rejected {rejected}; load samples {len(during)}, "
              f"with more than one request or a queue: {busy}")


if __name__ == "__main__":
    main()
