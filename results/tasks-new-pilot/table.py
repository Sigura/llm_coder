#!/usr/bin/env python3
"""Table for the tasks-new pilot (docs/tasks-new.md, B4): per task the round in which it was solved and, for each
failed round, the step at which it broke (the lowest step with a failing test; "build" when no test ran, e.g. a
compile error in every step). Usage: python3 results/tasks-new-pilot/table.py"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def broke_at(a):
    if a["passed"]:
        return "pass"
    tests = a.get("tests") or {}
    failed = sorted(n[:2] for n, ok in tests.items() if not ok)
    if not tests:
        return "build"
    ran = {n[:2] for n in tests}
    missing = sorted({"s1", "s2", "s3"} - ran)
    return min(failed + missing) if failed or missing else "?"


def share(a):
    tests = a.get("tests") or {}
    return f"{sum(tests.values())}/{len(tests)}" if tests else "0"


def main():
    for path in sorted(glob.glob(os.path.join(HERE, "2*-tasks-new-pilot-*.json"))):
        with open(path) as f:
            data = json.load(f)
        print(f"{os.path.basename(path)}: tools {data['meta'].get('tools')}\n")
        print("| task | solved in round | round 1 | round 2 | round 3 | round 4 | minutes |\n|---|---|---|---|---|---|---|")
        for r in data["results"]:
            rnd = next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)
            cells = [f"{broke_at(a)} ({share(a)})" for a in r["attempts"]] + ["" for _ in range(4 - len(r["attempts"]))]
            minutes = sum(a["seconds"] for a in r["attempts"]) / 60
            print(f"| {r['id']} | {rnd or '—'} | " + " | ".join(cells) + f" | {minutes:.0f} |")
        print("\nA cell is the step where the round broke (the lowest step with a failing test; build = no test ran) "
              "and the tests passed.")


if __name__ == "__main__":
    main()
