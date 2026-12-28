#!/usr/bin/env python3
"""Table for docs/hosted-compare.md: hosted API models against the local runs, all scored with the same tests.
Recounts from the result files. Usage: python3 results/hosted-compare/table.py"""
import glob
import json
import os
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = ("1", "2", "3")
# row name -> result file glob with {s} for the seed
ROWS = {
    "GigaChat-4-37B-A4B (API)": "2*-GigaChat-4-37B-A4B-api-s{s}.json",
    "GigaChat-4-708B-A41B (API)": "2*-GigaChat-4-708B-A41B-api-s{s}.json",
    "deepseek-v4-flash (API)": "2*-deepseek-v4-flash-api-s{s}.json",
    "DeepSeek V4.1 Flash 1017 fp8 (local KT)": "baselines/2*-deepseek-v4.1-flash-kt-solo-a3-s{s}-rescored.json",
    "Qwen3.8-27B (local llama.cpp)": "baselines/2*-qwen3.8-27b-rec-s{s}-rescored-rescored.json",
    "Qwen4-35B-A3B UD-Q6_K (local llama.cpp)": "baselines/2*-qwen4-35b-a3b-q6k-rec-s{s}-rescored.json",
}


def stats(path):
    """pass@1, pass@2, tests@2 and seconds over the first 2 attempts (the local DeepSeek runs have 3)."""
    with open(path) as f:
        d = json.load(f)
    s = d["summary"]["all"]
    first2 = [a for r in d["results"] for a in r["attempts"][:2]]
    return {"tasks": s["tasks"], "pass@1": s["pass@1"], "pass@2": s["pass@2"], "tests@2": s["tests@2"],
            "seconds": sum(a["seconds"] for a in first2), "attempts": len(first2),
            "capped": sum(a["capped"] for a in first2),
            "ktokens": sum(a.get("completion_tokens") or 0 for a in first2) / 1000}


def cell(vals, fmt):
    return f"{fmt.format(mean(vals))} ({' / '.join(fmt.format(v) for v in vals)})"


def main():
    rows = {}
    for name, pattern in ROWS.items():
        rows[name] = []
        for seed in SEEDS:
            found = sorted(glob.glob(os.path.join(HERE, pattern.format(s=seed))))
            if found:
                rows[name].append(stats(found[-1]))
    print("| model | seeds | pass@1 of 29 | pass@2 of 29 | tests@2 of 29 | seconds, 2 attempts |")
    print("|---|---|---|---|---|---|")
    for name, runs in rows.items():
        if not runs:
            print(f"| {name} | none | not run | not run | not run | not run |")
            continue
        assert all(r["tasks"] == 29 for r in runs), name
        print(f"| {name} | {len(runs)} | {cell([r['pass@1'] for r in runs], '{:.1f}')} | "
              f"{cell([r['pass@2'] for r in runs], '{:.1f}')} | {cell([r['tests@2'] for r in runs], '{:.2f}')} | "
              f"{cell([r['seconds'] for r in runs], '{:.0f}')} |")
    print()
    print("| model | attempts made, first 2 | attempts capped at max_tokens | completion tokens, thousands |")
    print("|---|---|---|---|")
    for name, runs in rows.items():
        if runs:
            print(f"| {name} | {cell([r['attempts'] for r in runs], '{:.1f}')} | "
                  f"{cell([r['capped'] for r in runs], '{:.1f}')} | {cell([r['ktokens'] for r in runs], '{:.0f}')} |")


if __name__ == "__main__":
    main()
