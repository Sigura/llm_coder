#!/usr/bin/env python3
"""Tables for C2 in docs/rounds-study.md: no hidden test output reaches a model. Qwen3.8 writes up to 8 inputs from
the task text; DeepSeek sees what its stored round-1 draft (and each later file) does on them, for up to 4 rounds, and
stops when it returns the file unchanged. Hidden tests only score. Compared with the stored round-1 draft, solo with
real test output (rounds-study) and solo with half the tests (A2, rounds-visible).
Usage: python3 results/probe-feedback/table.py"""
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

NS = (1, 2, 3, 4, 5)
SETS = ("joined", "joined2")


def read(path):
    with open(path) as f:
        return json.load(f)


def solved_by(r, n):
    return any(a["passed"] for a in r["attempts"][:n])


def code(a):
    m = re.findall(r"```[^\n]*\n(.*?)```", re.sub(r"<think>.*?</think>", "", a["reply"], flags=re.S), flags=re.S)
    return m[-1].strip() if m else None


def gather(pattern, key):
    out = {}
    for path in sorted(glob.glob(pattern)):
        m = re.search(key, os.path.basename(path))
        if m:
            out.setdefault(m["seed"] + m.groupdict().get("k", ""), []).extend(read(path)["results"])
    return out


def main():
    probe = {}
    metas = []
    for path in sorted(glob.glob(os.path.join(HERE, "2*-probe-feedback-*.json"))):
        m = re.search(r"(\d{8}-\d{6})-probe-feedback-(joined2?)-s(\d)-r(\d)\.json$", path)
        d = read(path)
        probe.setdefault((m[3], m[4]), []).extend(d["results"])
        metas.append((m[2], m[3], m[4], d["meta"], m[1]))
    solo = gather(os.path.join(RESULTS, "rounds-study", "2*-rounds-solo-joined*-s*.json"),
                  r"-rounds-solo-joined2?-s(?P<seed>\d)\.json$")
    half = gather(os.path.join(RESULTS, "rounds-visible", "2*-rounds-visible-solo-joined*-s*.json"),
                  r"-rounds-visible-solo-joined2?-s(?P<seed>\d)\.json$")

    print("Solved of 12 by round N (any round up to N passes all hidden tests), quality N (best round so far), solved "
          "by the last file (what one would ship without tests), minutes (probe-writing call included):\n")
    print("| arm | seed | sample | " + " | ".join(f"solved N={n}" for n in NS) + " | last file solved | quality N=4 | "
          "quality N=5 | min | min per solved (last file) |\n|---|---|---|" + "---|" * (len(NS) + 5))
    for name, runs, sample in (("round-1 draft alone (stored)", solo, "—"),):
        for seed, rs in sorted(runs.items()):
            print(f"| {name} | {seed} | {sample} | {sum(solved_by(r, 1) for r in rs)} | | | | | "
                  f"{sum(solved_by(r, 1) for r in rs)} | | | | |")
    for name, runs in (("solo, real test output (stored)", solo), ("solo, half the tests (A2, stored)", half)):
        for seed, rs in sorted(runs.items()):
            q4 = mean(max(pm.test_fraction(a) for a in r["attempts"][:4]) for r in rs)
            last = sum(r["attempts"][-1]["passed"] for r in rs)
            print(f"| {name} | {seed} | — | " + " | ".join(str(sum(solved_by(r, n) for r in rs)) for n in NS[:4])
                  + f" | — | {last} | {q4:.3f} | — | {sum(a['seconds'] for r in rs for a in r['attempts']) / 60:.0f} | |")
    for (seed, k), rs in sorted(probe.items()):
        if len(rs) != 12:
            print(f"| probe inputs | {seed} | {k} | incomplete: {len(rs)} task-runs |")
            continue
        q = {n: mean(max(pm.test_fraction(a) for a in r["attempts"][:n]) for r in rs) for n in (4, 5)}
        last = sum(r["attempts"][-1]["passed"] for r in rs)
        minutes = (sum(a["seconds"] for r in rs for a in r["attempts"])
                   + sum(r.get("probes", {}).get("seconds", 0) for r in rs)) / 60
        print(f"| probe inputs | {seed} | {k} | " + " | ".join(str(sum(solved_by(r, n) for r in rs)) for n in NS)
              + f" | {last} | {q[4]:.3f} | {q[5]:.3f} | {minutes:.0f} | "
              + (f"{minutes / last:.1f}" if last else "—") + " |")

    print("\nInputs and rounds per seed and sample:\n")
    print("| seed | sample | tasks with inputs | inputs | input runs | could not run | crash or non-zero exit | "
          "timed out | live rounds | file changed | stopped unchanged | draft passed, last file fails | "
          "draft failed, last file passes |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for (seed, k), rs in sorted(probe.items()):
        with_inputs = sum(1 for r in rs if r.get("probes", {}).get("inputs"))
        inputs = sum(len(r.get("probes", {}).get("inputs", [])) for r in rs)
        pr = [p for r in rs for a in r["attempts"] for p in a.get("probe_runs", [])]
        bad_input = sum(1 for p in pr if p["exit"] is None and p["stderr"].startswith(("setup failed", "compile error")))
        timeout = sum(1 for p in pr if p["exit"] is None and "timed out" in p["stderr"])
        nonzero = sum(1 for p in pr if p["exit"] not in (None, 0))
        live = [(r["attempts"][i - 1], a) for r in rs for i, a in enumerate(r["attempts"]) if i >= 1]
        changed = sum(1 for prev, a in live if code(a) is not None and code(a) != code(prev))
        stopped = sum(1 for r in rs if r["attempts"][-1].get("unchanged"))
        broke = sum(1 for r in rs if r["attempts"][0]["passed"] and not r["attempts"][-1]["passed"])
        fixed = sum(1 for r in rs if not r["attempts"][0]["passed"] and r["attempts"][-1]["passed"])
        print(f"| {seed} | {k} | {with_inputs} of {len(rs)} | {inputs} | {len(pr)} | {bad_input} | {nonzero} | "
              f"{timeout} | {len(live)} | {changed} | {stopped} | {broke} | {fixed} |")

    print("\nPer task: hidden tests passed per round (s = stopped with the file unchanged):\n")
    print("| set | seed | sample | task | inputs | rounds |\n|---|---|---|---|---|---|")
    for s, seed, k, _, _ in metas:
        path = glob.glob(os.path.join(HERE, f"2*-probe-feedback-{s}-s{seed}-r{k}.json"))[0]
        for r in read(path)["results"]:
            fr = " / ".join(f"{pm.test_fraction(a):.2f}" + ("s" if a.get("unchanged") else "") for a in r["attempts"])
            print(f"| {s} | {seed} | {k} | {r['id']} | {len(r.get('probes', {}).get('inputs', []))} | {fr} |")
    print()
    for s, seed, k, meta, end in metas:
        print(f"- {s} s{seed} r{k}: {meta['started']} to {end}; python3 {meta['tools'].get('python3')}; kotlinc "
              f"{meta['tools'].get('kotlinc')}; resumed {len(meta.get('resumed', []))}")


if __name__ == "__main__":
    main()
