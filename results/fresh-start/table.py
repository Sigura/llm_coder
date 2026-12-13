#!/usr/bin/env python3
"""Tables for C1 (fresh start in round 3) and C3 (names of tests that got worse) in docs/rounds-study.md.
DeepSeek alone, rounds 1-2 replayed from the stored runs, live rounds 3-4 in three arms: control (normal fix rounds;
sample 1 = the stored rounds 3-4, sample 2 = run here), fresh start, regressed-test names.
Recounts everything from the result files. Usage: python3 results/fresh-start/table.py [--diffs DIR]
(--diffs writes the diff of every task-run of the new arms first solved in round 3 or 4, for the test fitting check)."""
import argparse
import csv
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

LABEL = re.compile(r"^(?P<end>\d{8}-\d{6})-fresh-start-(?P<arm>ctl|new|reg)-(?P<set>joined2?|small)-s(?P<seed>\d)"
                   r"-r(?P<k>\d)\.json$")
GROUPS = {"harder": ("joined", "joined2"), "small": ("small",)}
ARMS = {"ctl1": "control, sample 1 (stored)", "ctl2": "control, sample 2", "new1": "fresh start, sample 1",
        "new2": "fresh start, sample 2", "reg1": "regressed names, sample 1", "reg2": "regressed names, sample 2"}
NS = (2, 3, 4)
STORED_BASE = {("joined", "1"): "20261126-102206-deepseek-v4.1-flash-joined-s1.json",
               ("joined2", "1"): "20261126-201830-deepseek-v4.1-flash-joined2-s1.json",
               ("joined", "2"): "20261128-214748-deepseek-v4.1-flash-joined-s2.json",
               ("joined2", "2"): "20261129-083408-deepseek-v4.1-flash-joined2-s2.json"}


def read(path):
    with open(path) as f:
        return json.load(f)


def load():
    """{(arm, set, seed): run}"""
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-fresh-start-*.json"))):
        m = LABEL.match(os.path.basename(path))
        if m:
            runs[(f"{m['arm']}{m['k']}", m["set"], m["seed"])] = {**read(path), "end": m["end"]}
    for path in sorted(glob.glob(os.path.join(RESULTS, "rounds-study", "2*-rounds-solo-joined*-s*.json"))):
        m = re.search(r"(\d{8}-\d{6})-rounds-solo-(joined2?)-s(\d)\.json$", path)
        runs[("ctl1", m[2], m[3])] = {**read(path), "end": m[1]}
    for path in sorted(glob.glob(os.path.join(RESULTS, "rounds-small", "2*-rounds-small-solo-s*.json"))):
        m = re.search(r"(\d{8}-\d{6})-rounds-small-solo-s(\d)\.json$", path)
        runs[("ctl1", "small", m[2])] = {**read(path), "end": m[1]}
    return runs


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def won(r, n=4):
    rnd = solved_round(r)
    return rnd is not None and rnd <= n


def quality(r, n):
    return max(pm.test_fraction(a) for a in r["attempts"][:n])


def classes():
    """{(set, seed, task): failure class} for the stored DeepSeek-alone base runs (harder tasks only)."""
    out = {}
    base = {v: k for k, v in STORED_BASE.items()}
    with open(os.path.join(RESULTS, "joined-failures", "failures.csv")) as f:
        for row in csv.DictReader(f):
            key = base.get(os.path.basename(row["result_file"]))
            if row["setup"] == "DeepSeek alone" and key:
                out[(key[0], key[1], row["task"])] = row["class_name"]
    return out


def sign_p(x, y):
    n, k = x + y, min(x, y)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def find(runs, arm, s, seed, task):
    return next((x for x in runs.get((arm, s, seed), {}).get("results", []) if x["id"] == task), None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diffs", metavar="DIR")
    args = ap.parse_args()
    runs = load()
    for group, sets in GROUPS.items():
        n_tasks = len({r["id"] for (a, s, _), run in runs.items() if a == "ctl1" and s in sets for r in run["results"]})
        print(f"\n### {group} tasks ({n_tasks})\n\nPer seed and sample (solved of {n_tasks}; quality = mean share of "
              "hidden tests passed by the best round so far; minutes over all rounds, the replayed rounds 1-2 "
              "included):\n")
        print("| arm | seed | solved N=2 | solved N=3 | solved N=4 | quality N=4 | min total | min per solved N=4 |"
              "\n|---|---|---|---|---|---|---|---|")
        for arm, name in ARMS.items():
            rows = []
            for seed in sorted({k[2] for k in runs if k[0] == arm and k[1] in sets}):
                rs = [r for s in sets for r in runs.get((arm, s, seed), {}).get("results", [])]
                if len(rs) != n_tasks:
                    print(f"| {name} | {seed} | incomplete: {len(rs)} task-runs | | | | | |")
                    continue
                solved = {n: sum(won(r, n) for r in rs) for n in NS}
                q = mean(quality(r, 4) for r in rs)
                minutes = sum(a["seconds"] for r in rs for a in r["attempts"]) / 60
                rows.append((solved, q, minutes))
                per = f"{minutes / solved[4]:.1f}" if solved[4] else "—"
                print(f"| {name} | {seed} | " + " | ".join(str(solved[n]) for n in NS)
                      + f" | {q:.3f} | {minutes:.0f} | {per} |")
            if len(rows) > 1:
                tot = sum(s[4] for s, _, _ in rows)
                print(f"| {name} | mean | " + " | ".join(f"{mean(s[n] for s, _, _ in rows):.1f}" for n in NS)
                      + f" | {mean(q for _, q, _ in rows):.3f} | {mean(m for *_, m in rows):.0f} | "
                      + (f"{sum(m for *_, m in rows) / tot:.1f}" if tot else "—") + " |")

    live = {}
    for group, sets in GROUPS.items():
        live[group] = [(s, seed, r["id"]) for (a, s, seed), run in sorted(runs.items()) if a == "ctl2" and s in sets
                       for r in run["results"] if not won(r, 2)]
    print("\nTask-runs that failed round 2 (same rounds 1-2 in every arm), solved by round 4: pairs (both / neither / "
          "only first / only second; two-sided sign test on the discordant pairs). Live minutes = rounds 3-4 of these "
          "task-runs:\n")
    print("| tasks | comparison | task-runs | both | neither | only first | only second | sign test p |"
          " live min first | live min second |\n|---|---|---|---|---|---|---|---|---|---|")
    pairs = (("ctl1", "ctl2"), ("new1", "new2"), ("reg1", "reg2"), ("new1", "ctl2"), ("new2", "ctl2"),
             ("new1", "ctl1"), ("new2", "ctl1"), ("reg1", "ctl2"), ("reg2", "ctl2"), ("reg1", "ctl1"), ("reg2", "ctl1"))
    for group in GROUPS:
        for x, y in pairs:
            keys = [k for k in live[group] if find(runs, x, *k) and find(runs, y, *k)]
            if not keys:
                continue
            a = [won(find(runs, x, *k)) for k in keys]
            b = [won(find(runs, y, *k)) for k in keys]
            both = sum(p and q for p, q in zip(a, b))
            neither = sum(not p and not q for p, q in zip(a, b))
            oa, ob = sum(p and not q for p, q in zip(a, b)), sum(q and not p for p, q in zip(a, b))
            lm = [sum(a_["seconds"] for k in keys for a_ in find(runs, arm, *k)["attempts"][2:]) / 60 for arm in (x, y)]
            note = " (noise)" if (x[:3] == y[:3]) else ""
            print(f"| {group} | {ARMS[x]} vs {ARMS[y]}{note} | {len(keys)} | {both} | {neither} | {oa} | {ob} | "
                  f"{sign_p(oa, ob):.2f} | {lm[0]:.0f} | {lm[1]:.0f} |")

    cls = classes()
    print("\nBy failure class (harder tasks; class of the stored round-2 failure from results/joined-failures/"
          "failures.csv): solved by round 4 of the task-runs that failed round 2, summed over samples:\n")
    print("| class | task-runs | control (2 samples) | fresh start (2 samples) | regressed names (2 samples) |"
          "\n|---|---|---|---|---|")
    by = {}
    for k in live["harder"]:
        by.setdefault(cls.get(k, "not in the file"), []).append(k)
    for c, keys in sorted(by.items()):
        cells = []
        for arms in (("ctl1", "ctl2"), ("new1", "new2"), ("reg1", "reg2")):
            got = [won(find(runs, arm, *k)) for k in keys for arm in arms if find(runs, arm, *k)]
            cells.append(f"{sum(got)} of {len(got)}")
        print(f"| {c} | {len(keys)} | " + " | ".join(cells) + " |")

    print("\nTask-runs that failed round 2: round first solved per arm (— = not in 4 rounds, ? = not run yet):\n")
    print("| set | seed | task | class | " + " | ".join(ARMS) + " |\n|---|---|---|---|" + "---|" * len(ARMS))
    for group in GROUPS:
        for k in live[group]:
            cells = []
            for arm in ARMS:
                r = find(runs, arm, *k)
                cells.append("?" if r is None else (str(solved_round(r)) if solved_round(r) else "—"))
            print(f"| {k[0]} | {k[1]} | {k[2]} | {cls.get(k, '')} | " + " | ".join(cells) + " |")

    print("\nC3: feedback blocks naming tests that passed earlier and fail now. A block after round 2 names the same "
          "tests in every arm (same rounds 1-2), so the control's round 3 shows how often they come back without the "
          "block. A block after round 3 follows a different round 3 in each arm; the control row counts the tests "
          "its own round 3 broke.\n")
    print("| tasks | sample | after round | live rounds fed | with a block | named tests | passed again next round |"
          " control: same tests passed again in round 3 | control: own regressions after round 3, passed again |"
          "\n|---|---|---|---|---|---|---|---|---|")
    for group, sets in GROUPS.items():
        for k_ in ("1", "2"):
            for rnd in (2, 3):
                fed = blocks = named = again = c_named = c_again = 0
                c_own = c_own_again = 0
                for (arm, s, seed), run in sorted(runs.items()):
                    if arm != f"reg{k_}" or s not in sets:
                        continue
                    for r in run["results"]:
                        at = r["attempts"]
                        if len(at) <= rnd:
                            continue
                        fed += 1
                        names = at[rnd - 1].get("regressed")
                        ctl = find(runs, "ctl2", s, seed, r["id"])
                        if rnd == 3 and ctl and len(ctl["attempts"]) > 3:
                            before = {n for a in ctl["attempts"][:2] for n, ok in a.get("tests", {}).items() if ok}
                            own = sorted(before - {n for n, ok in ctl["attempts"][2].get("tests", {}).items() if ok})
                            c_own += len(own)
                            c_own_again += sum(ctl["attempts"][3].get("tests", {}).get(n, False) for n in own)
                        if not names:
                            continue
                        blocks += 1
                        named += len(names)
                        nxt = at[rnd].get("tests", {})
                        again += sum(nxt.get(n, False) for n in names)
                        if rnd == 2 and ctl and len(ctl["attempts"]) > 2:
                            c_named += len(names)
                            c_again += sum(ctl["attempts"][2].get("tests", {}).get(n, False) for n in names)
                ctl_cell = f"{c_again} of {c_named}" if rnd == 2 else "—"
                own_cell = f"{c_own_again} of {c_own}" if rnd == 3 else "—"
                print(f"| {group} | {k_} | {rnd} | {fed} | {blocks} | {named} | {again} | {ctl_cell} | {own_cell} |")

    if args.diffs:
        for (arm, s, seed), run in sorted(runs.items()):
            if arm == "ctl1":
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
        if arm == "ctl1":
            continue
        meta = run["meta"]
        start = datetime.strptime(meta["started"], "%Y-%m-%d %H:%M:%S")
        end = datetime.strptime(run["end"], "%Y%m%d-%H%M%S")
        during = [(r, q) for t, r, q in load_rows if start <= t <= end and r != "NA"]
        busy = sum(1 for r, q in during if float(r) > 1 or float(q) > 0)
        rejected = sum(1 for r in run["results"] for a in r["attempts"] if a["output"].startswith("server rejected"))
        tools = meta.get("tools", {})
        print(f"- {s} s{seed} {arm}: {start:%m-%d %H:%M} to {end:%m-%d %H:%M}; python3 {tools.get('python3')}; "
              f"kotlinc {tools.get('kotlinc')}; rejected {rejected}; resumed {len(meta.get('resumed', []))}; "
              f"load samples {len(during)}, with more than one request or a queue: {busy}")


if __name__ == "__main__":
    main()
