#!/usr/bin/env python3
"""Table for A3 (docs/rounds-study.md): round 3 with and without the confidence pointer, counts per setup and seed.
Usage: python3 results/pointer-study/table.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "stack" / "scripts"))
from pointer_study import table  # noqa: E402

if __name__ == "__main__":
    table(HERE)
