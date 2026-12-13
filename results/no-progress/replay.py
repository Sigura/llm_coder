#!/usr/bin/env python3
"""No-progress stop rule replayed on the stored 4-round runs (docs/rounds-study.md, "No-progress stop").
A task-run stops after round r when r fails with the same test output as round r-1. Counts the rounds that would not
run and the solves that came after the stop. Three ways to call two outputs the same: exact text, normalised text
(temp dir names, line numbers, times, addresses blanked), and the same set of failing test names.
Usage: python3 results/no-progress/replay.py [--list]"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..")
STUDIES = (
    ("rounds-study", "12 hard, all tests", r"rounds-(?P<setup>solo|rq8)-joined2?-s(?P<seed>\d)"),
    ("rounds-visible", "12 hard, half visible (A2)", r"rounds-visible-(?P<setup>solo|rq8)-joined2?-s(?P<seed>\d)"),
    ("rounds-small", "29 small (A1)", r"rounds-small-(?P<setup>solo|rq8)-s(?P<seed>\d)"),
)
SETUPS = {"solo": "DeepSeek alone", "rq8": "DS + Qwen3.8 review"}

NORMALISE = (
    (re.compile(r"/tmp/[\w.-]+"), "/tmp/X"),
    (re.compile(r"\bline \d+"), "line N"),
    (re.compile(r"0x[0-9a-fA-F]+"), "0xN"),
    (re.compile(r"\d+(\.\d+)?\s*(ms|s|sec|seconds)\b"), "T"),
)
FAIL_NAME = re.compile(r"^FAIL ([^:\n]+?)(?::|$)", re.M)


def feedback(a):
    return a.get("visible_output") or a["output"]


def norm(text):
    for pat, rep in NORMALISE:
        text = pat.sub(rep, text)
    return text


def fail_names(text):
    names = frozenset(n.strip() for n in FAIL_NAME.findall(text))
    return names or text


COMPARE = {"exact": lambda t: t, "normalised": norm, "failing tests": fail_names}


def stop_round(attempts, key):
    for r in range(2, len(attempts) + 1):
        prev, cur = attempts[r - 2], attempts[r - 1]
        if not cur["passed"] and key(feedback(cur)) == key(feedback(prev)):
            return r
    return None


def main():
    listing = "--list" in sys.argv
    print("| tasks | setup | seed | rounds run | " + " | ".join(
        f"{c}: saved / solves lost" for c in COMPARE) + " |")
    print("|---|---|---|---|" + "---|" * len(COMPARE))
    details = []
    total_rounds, totals = 0, {c: [0, 0] for c in COMPARE}
    for study, title, pattern in STUDIES:
        runs = {}
        for path in sorted(glob.glob(os.path.join(RESULTS, study, "2*.json"))):
            m = re.search(pattern, os.path.basename(path))
            if m:
                with open(path) as f:
                    runs.setdefault((m["setup"], m["seed"]), []).extend(json.load(f)["results"])
        for (setup, seed), results in sorted(runs.items()):
            cells = []
            for name, key in COMPARE.items():
                saved = lost = 0
                for r in results:
                    at = r["attempts"]
                    s = stop_round(at, key)
                    if s is None or s == len(at):
                        continue
                    saved += len(at) - s
                    solved = at[-1]["passed"]
                    lost += solved
                    details.append((name, study, setup, seed, r["id"], s, len(at), solved))
                cells.append(f"{saved} / {lost}")
                totals[name][0] += saved
                totals[name][1] += lost
            rounds = sum(len(r["attempts"]) for r in results)
            total_rounds += rounds
            print(f"| {title} | {SETUPS[setup]} | {seed} | {rounds} | " + " | ".join(cells) + " |")
    print(f"| all | both | all | {total_rounds} | " + " | ".join(f"{a} / {b}" for a, b in totals.values()) + " |")
    if listing:
        print("\ncompare | study | setup | seed | task | stop after round | rounds run | solved later")
        for d in details:
            print(" | ".join(map(str, d)))


if __name__ == "__main__":
    main()
