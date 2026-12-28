# 16. py_grid_route

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Implement `route(grid: list[str]) -> tuple[int, str] | None`.

The grid has rows of equal length. Cells: `S` start (exactly one), `E` end (exactly one), `#` wall, `.` cost 1,
digits `1`-`9` cost that digit, and lowercase letters which are teleport pads (each letter appears exactly 0 or 2
times). Moving into a cell costs that cell's cost (`S` and `E` cost 1; a pad costs 1). Moves are `U`, `D`, `L`,
`R` to orthogonal neighbours. Standing on a pad, you may additionally use move `T` to jump to the other pad with the
same letter for cost 2.

Return `(total_cost, moves)` for a cheapest path from S to E, where among all cheapest paths `moves` is the
lexicographically smallest string over the alphabet ordered `D < L < R < T < U` (a shorter string that is a prefix
of another is smaller). Return `None` if E is unreachable. Grids up to 60x60 must finish in well under a second.
Raise `ValueError` for malformed grids (ragged rows, not exactly one S/E, a letter appearing once or more than twice,
unknown characters).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `8/8 passed` and the exit code is 0 (the reference solution prints exactly that).
- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and shows expected vs actual.
- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to spot-check a reply by hand.

## How to check

```bash
mkdir check && cd check
# save the model's code as solution.py
# save from this card: test.py, _runner.py
python3 -s -E test.py
```

## Results that mention this task

- [config-study.md › Summary](../config-study.md#summary)
- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)

## Test file `test.py`

```python
import random
import time

from solution import route


def test_simple():
    assert route(["S.E"]) == (2, "RR")
    assert route(["S#E"]) is None


def test_weights():
    g = ["S9E",
         "..."]
    assert route(g) == (4, "DRRU")


def test_tie_break_order():
    g = ["S.",
         ".E"]
    assert route(g) == (2, "DR")
    g = ["...",
         ".S.",
         "..E"]
    assert route(g) == (2, "DR")


def test_teleport():
    g = ["Sa#....",
         "###.#a#",
         "E.....#"]
    assert route(g) == (9, "RTDLLLLL")


def test_teleport_tie():
    g = ["SaE",
         "#.#",
         "#a#"]
    assert route(g) == (2, "RR")


def test_errors():
    for bad in [["S.", "."], ["..", ".E"], ["SS", "EE"], ["Sa", ".E"], ["Saaa", "...E"], ["S?E"]]:
        try:
            route(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")


DIRS = {"D": (1, 0), "L": (0, -1), "R": (0, 1), "U": (-1, 0)}


def cell_cost(ch):
    return int(ch) if ch.isdigit() else 1


def min_cost_bruteforce(g):
    # Bellman-Ford style relaxation, independent of the solution's algorithm
    h, w = len(g), len(g[0])
    pads = {}
    for r in range(h):
        for c in range(w):
            if g[r][c].islower():
                pads.setdefault(g[r][c], []).append((r, c))
            if g[r][c] == "S":
                s = (r, c)
            if g[r][c] == "E":
                e = (r, c)
    inf = float("inf")
    dist = {s: 0}
    changed = True
    while changed:
        changed = False
        for (r, c), d in list(dist.items()):
            nbrs = []
            for dr, dc in DIRS.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and g[nr][nc] != "#":
                    nbrs.append(((nr, nc), cell_cost(g[nr][nc])))
            if g[r][c].islower():
                a, b = pads[g[r][c]]
                nbrs.append((b if a == (r, c) else a, 2))
            for p, cost in nbrs:
                if d + cost < dist.get(p, inf):
                    dist[p] = d + cost
                    changed = True
    return dist.get(e)


def replay(g, moves):
    h, w = len(g), len(g[0])
    pads = {}
    for r in range(h):
        for c in range(w):
            if g[r][c].islower():
                pads.setdefault(g[r][c], []).append((r, c))
            if g[r][c] == "S":
                pos = (r, c)
    total = 0
    for m in moves:
        if m == "T":
            a, b = pads[g[pos[0]][pos[1]]]
            pos = b if a == pos else a
            total += 2
        else:
            dr, dc = DIRS[m]
            pos = (pos[0] + dr, pos[1] + dc)
            assert g[pos[0]][pos[1]] != "#"
            total += cell_cost(g[pos[0]][pos[1]])
    assert g[pos[0]][pos[1]] == "E"
    return total


def lex_min_bruteforce(g, best):
    # BFS over move strings in lexicographic order limited by cost; only for tiny grids
    h, w = len(g), len(g[0])
    pads = {}
    for r in range(h):
        for c in range(w):
            if g[r][c].islower():
                pads.setdefault(g[r][c], []).append((r, c))
            if g[r][c] == "S":
                s = (r, c)
    results = []

    def dfs(pos, cost, path, seen):
        if cost > best:
            return
        if g[pos[0]][pos[1]] == "E":
            if cost == best:
                results.append(path)
            return
        for m in "DLRTU":
            if m == "T":
                if not g[pos[0]][pos[1]].islower():
                    continue
                a, b = pads[g[pos[0]][pos[1]]]
                np, c2 = (b if a == pos else a), 2
            else:
                dr, dc = DIRS[m]
                np = (pos[0] + dr, pos[1] + dc)
                if not (0 <= np[0] < h and 0 <= np[1] < w) or g[np[0]][np[1]] == "#":
                    continue
                c2 = cell_cost(g[np[0]][np[1]])
            if np in seen:
                continue
            dfs(np, cost + c2, path + m, seen | {np})

    dfs(s, 0, "", {s})
    return min(results) if results else None


def random_grid(rng, h, w):
    cells = [[rng.choice("....123#") for _ in range(w)] for _ in range(h)]
    spots = rng.sample([(r, c) for r in range(h) for c in range(w)], 6)
    for (r, c), ch in zip(spots, "SEabab"):
        cells[r][c] = ch
    return ["".join(row) for row in cells]


def test_random_small_against_bruteforce():
    rng = random.Random(3)
    for _ in range(150):
        g = random_grid(rng, rng.randint(3, 4), rng.randint(3, 4))
        best = min_cost_bruteforce(g)
        got = route(g)
        if best is None:
            assert got is None, (g, got)
            continue
        assert got is not None and got[0] == best, (g, got, best)
        assert replay(g, got[1]) == best, (g, got)
        assert got[1] == lex_min_bruteforce(g, best), (g, got, lex_min_bruteforce(g, best))


def test_large_fast():
    rng = random.Random(11)
    g = random_grid(rng, 60, 60)
    t = time.monotonic()
    got = route(g)
    assert time.monotonic() - t < 2.0
    best = min_cost_bruteforce(g)
    assert (got is None and best is None) or (got[0] == best and replay(g, got[1]) == best)


from _runner import main
main(globals())
```

## Helper `_runner.py`

```python
import os
import sys
import traceback


def main(namespace):
    tests = [(name, fn) for name, fn in namespace.items() if name.startswith("test_") and callable(fn)]
    if os.environ.get("CE_TESTS_ONLY"):
        with open(os.environ["CE_TESTS_ONLY"]) as f:
            only = set(f.read().splitlines())
        tests = [(name, fn) for name, fn in tests if name in only]
    report = open(os.environ["CE_TEST_REPORT"], "a") if os.environ.get("CE_TEST_REPORT") else None
    failed = 0
    for name, fn in tests:
        try:
            fn()
            ok = True
        except Exception:
            ok = False
            failed += 1
            tb = traceback.format_exc().strip().splitlines()
            print(f"FAIL {name}: " + "\n  ".join(tb[-4:]))
        if report:
            report.write(f"{'PASS' if ok else 'FAIL'}\t{name}\t0\n")
            report.flush()
    print(f"{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
```
