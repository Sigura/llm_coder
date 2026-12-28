# 37. py_build

Set: 12 joined tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
Write one Python module for a tiny make-like build planner. It consists of four parts; implement all of them in
the same file. The functions and classes of parts 1-3 are tested on their own too, so keep their exact names and
signatures. Standard library only (`fnmatch` and `glob` are not allowed).

## Part 1

Implement `parse_rules(text: str) -> dict[str, list[str]]` for Makefile-like rule lines.

- A line ending with a backslash continues on the next line: the backslash and the line break are replaced by one
  space. Then `#` starts a comment up to the end of the line, and blank lines are skipped.
- Every remaining line is `TARGETS: DEPS`: one or more targets, a `:`, zero or more dependencies, all separated by
  spaces or tabs. Names are any non-empty runs of other characters except `:`. A line without exactly one `:` or
  without a target raises `ValueError`.
- Each target maps to its dependencies in order, without duplicates (keep the first occurrence). A target that
  appears in several lines collects the dependencies of all of them, in line order. A target never depends on
  itself (`a: a` raises `ValueError`).
- Return the targets in the order of their first appearance (a `dict` keeps insertion order).

## Part 2

Implement `match(pattern: str, path: str) -> bool` for glob patterns over `/`-separated paths.

- `?` matches one character except `/`; `*` matches any run (possibly empty) of characters except `/`.
- `[abc]`, `[a-z]` and `[!abc]` match one character (not `/`) from or not from the set; a `]` right after `[` or
  `[!` is a literal member. An unclosed `[` is a literal `[`.
- A path segment that is exactly `**` matches zero or more whole segments, except as the last segment of the
  pattern, where it matches one or more: `a/**/b` matches `a/b` and `a/x/y/b`, `**/c` matches `c` and `x/c`,
  `a/**` matches `a/x` and `a/x/y` but not `a`. `**` inside a segment (`a**b`) acts like `*`.
- Everything else matches itself literally. The whole path must match.

## Part 3

Implement `toposort(graph: dict[str, list[str]]) -> list[str]` and `class CycleError(ValueError)` with an attribute
`cycle: list[str]`.

- `graph` maps a node to the nodes it depends on; nodes that only appear as dependencies are nodes too. Return
  every node exactly once, each after all of its dependencies.
- Among the nodes that are ready at a time, always take the alphabetically smallest (so the order is unique).
- If there is a cycle, raise `CycleError` whose `cycle` is one cycle as a closed path `[n1, n2, ..., n1]` where each
  node depends on the next. Choose it as follows: start at the alphabetically smallest node that lies on any cycle
  (a node depending on itself counts); then repeatedly go to the alphabetically smallest dependency of the current
  node that is either the start node or can reach the start node without passing through a node already on the
  path, until the start node is reached again.

## Part 4: `plan`

Implement `plan(rules_text: str, files: dict[str, int], goals: list[str]) -> list[str]` using the parts above.

- Rules come from `parse_rules`. A dependency may be a glob pattern (it contains `*`, `?` or `[`): it stands for
  every path in `files` it matches (part 2), in sorted order; a pattern that matches nothing is simply dropped.
  `files` maps existing file paths to their modification times.
- A goal is a target name or a pattern; a pattern goal stands for every matching rule target, in sorted order.
  A goal that is neither a target nor an existing file raises `ValueError`; so does a pattern goal that matches no
  target. With no goals, the goal is the first target of the rules.
- A name with no rule must exist in `files`, else `ValueError` (`"no rule to make X"`). A target with a rule is
  out of date when it is not in `files`, or any dependency is out of date, or any dependency's time is newer than
  the target's time (a dependency that is out of date counts as newer).
- Consider only the targets reachable from the goals. Return the out-of-date targets in the order of `toposort`
  over that subgraph (after glob expansion). Cycles raise `CycleError`, as in part 3.

Environment: Python 3.15 (CPython).
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `18/18 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 12 joined tasks](../config-study.md#per-task-discrimination-12-joined-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Seed 2 on the 12 joined tasks](../ff-study.md#seed-2-on-the-12-joined-tasks)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [joined-failures.md › Inventory](../joined-failures.md#inventory)
- [joined-failures.md › Classes](../joined-failures.md#classes)
- [joined-failures.md › Check a: the three tasks that almost never pass](../joined-failures.md#check-a-the-three-tasks-that-almost-never-pass)
- [joined-failures.md › Findings](../joined-failures.md#findings)
- [joined-failures.md › Rescore after two test fixes](../joined-failures.md#rescore-after-two-test-fixes)
- [joined-failures.md › Second rescore](../joined-failures.md#second-rescore)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [joined-failures.md › Changed rows](../joined-failures.md#changed-rows)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › Setup details](../rounds-study.md#setup-details)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.py`

```python
from solution import CycleError, match, parse_rules, plan, toposort


def raises(fn, *args, exc=ValueError):
    try:
        fn(*args)
    except exc as e:
        return e
    raise AssertionError(f"no {exc.__name__} for {fn.__name__}{args!r}")


# --- rules
def test_rules_basic():
    text = "app: main.o util.o\nmain.o: main.c util.h\n\nutil.o: util.c util.h\n"
    assert parse_rules(text) == {"app": ["main.o", "util.o"], "main.o": ["main.c", "util.h"],
                                 "util.o": ["util.c", "util.h"]}
    assert list(parse_rules(text)) == ["app", "main.o", "util.o"]


def test_rules_multi_target_merge_dedupe():
    text = "a b:\tx y x\n# comment line\nb: z y   # trailing comment\nclean:\n"
    assert parse_rules(text) == {"a": ["x", "y"], "b": ["x", "y", "z"], "clean": []}


def test_rules_continuation():
    text = "all: one \\\n  two\\\nthree # c \\\nfour: x\n"
    # the comment swallows the joined rest of its line
    assert parse_rules(text) == {"all": ["one", "two", "three"]}


def test_rules_errors():
    for text in ["just words\n", "a: b: c\n", ": b\n", "a: a\n", "a: b\na: c a\n", "x:y:\n"]:
        raises(parse_rules, text)
    assert parse_rules("  \n# only\n") == {}


# --- glob
def test_glob_simple():
    assert match("*.c", "main.c") and not match("*.c", "src/main.c")
    assert match("src/*.c", "src/main.c") and match("src/*", "src/") is True
    assert match("?.h", "a.h") and not match("?.h", "ab.h") and not match("a?b", "a/b")
    assert match("*", "") is True and not match("*", "a/b")
    assert match("a.c", "a.c") and not match("a.c", "abc")


def test_glob_classes():
    assert match("[abc].o", "b.o") and not match("[abc].o", "d.o")
    assert match("x[0-9][0-9]", "x42") and not match("x[0-9]", "xa")
    assert match("[!a-c]*", "dog") and not match("[!a-c]*", "cat")
    assert match("[]x]", "]") and match("[!]]", "a") and not match("[!]]", "]")
    assert match("a[b", "a[b") and not match("a[b", "ab")
    assert match("[.+(]", "+") and match("f(x)[)]", "f(x))")


def test_glob_double_star():
    assert match("a/**/b", "a/b") and match("a/**/b", "a/x/y/b") and not match("a/**/b", "a/x/c")
    assert match("**/c", "c") and match("**/c", "x/y/c") and not match("**/c", "xc")
    assert match("a/**", "a/x") and match("a/**", "a/x/y") and not match("a/**", "a")
    assert match("**", "a/b") and match("**", "x")
    assert match("src/**/*.c", "src/main.c") and match("src/**/*.c", "src/lib/x/y.c")
    assert match("a**b", "axxb") and not match("a**b", "ax/xb")
    assert match("**/**/z", "z") and match("a/**/**/b", "a/q/b")


# --- toposort
def test_topo_order():
    g = {"app": ["main.o", "util.o"], "main.o": ["main.c"], "util.o": ["util.c"]}
    assert toposort(g) == ["main.c", "main.o", "util.c", "util.o", "app"]
    assert toposort({"b": [], "a": [], "c": ["b"]}) == ["a", "b", "c"]
    assert toposort({}) == []


def test_topo_smallest_ready():
    g = {"z": [], "y": ["z"], "a": ["y"], "m": []}
    assert toposort(g) == ["m", "z", "y", "a"]


def test_topo_cycle_simple():
    e = raises(toposort, {"a": ["b"], "b": ["c"], "c": ["a"], "d": []}, exc=CycleError)
    assert isinstance(e, ValueError) and e.cycle == ["a", "b", "c", "a"]
    assert raises(toposort, {"x": ["x"]}, exc=CycleError).cycle == ["x", "x"]


def test_topo_cycle_choice():
    # 'a' is not on a cycle; 'b' is the smallest node on one. From b: c leads back, d too -> c (smaller).
    g = {"a": ["b"], "b": ["d", "c"], "c": ["e"], "d": ["b"], "e": ["b"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["b", "c", "e", "b"]
    # a <-> b is a cycle and 'a' is smaller than 's'
    g = {"s": ["a"], "a": ["b"], "b": ["a", "s"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["a", "b", "a"]
    g = {"s": ["t"], "t": ["u", "s"], "u": ["t"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["s", "t", "s"]
    # 'p' -> 'q' -> 'r' -> 'q': q, not p, is the smallest node on a cycle
    g = {"p": ["q"], "q": ["r"], "r": ["q", "z"], "z": ["r"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["q", "r", "q"]


def test_topo_cycle_path_blocked():
    # b -> c -> d -> b and b -> c -> e -> c: from c the smallest dep 'd' leads back to b; e only via c
    g = {"b": ["c"], "c": ["e", "d"], "d": ["b"], "e": ["c"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["b", "c", "d", "b"]
    # a -> c -> a: 'a' is the smallest node on a cycle
    g = {"b": ["c"], "c": ["a", "d"], "a": ["c"], "d": ["b"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["a", "c", "a"]
    # from c, dep 'b' reaches a only through c itself (already on the path): skip it
    g = {"a": ["c"], "c": ["b", "d"], "b": ["c"], "d": ["a"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["a", "c", "d", "a"]
    g = {"m": ["n"], "n": ["k", "o"], "k": ["n", "m"], "o": ["m"]}
    assert raises(toposort, g, exc=CycleError).cycle == ["k", "m", "n", "k"]


# --- integration
RULES = """\
app: main.o util.o
main.o: main.c util.h
util.o: util.c util.h
docs: docs/**/*.md
test: app tests/*.py
"""


def test_plan_fresh_build():
    files = {"main.c": 1, "util.c": 1, "util.h": 1}
    assert plan(RULES, files, []) == ["main.o", "util.o", "app"]


def test_plan_up_to_date_and_partial():
    files = {"main.c": 1, "util.c": 1, "util.h": 1, "main.o": 5, "util.o": 5, "app": 6}
    assert plan(RULES, files, []) == []
    assert plan(RULES, dict(files, **{"main.c": 7}), ["app"]) == ["main.o", "app"]
    assert plan(RULES, dict(files, **{"util.h": 7}), ["app"]) == ["main.o", "util.o", "app"]
    # equal times are not newer
    assert plan(RULES, dict(files, **{"util.o": 6}), ["app"]) == []
    assert plan(RULES, dict(files, **{"util.o": 7}), ["app"]) == ["app"]
    assert plan(RULES, dict(files, **{"app": 4}), ["main.o"]) == []


def test_plan_globs():
    files = {"main.c": 1, "util.c": 1, "util.h": 1, "main.o": 5, "util.o": 5, "app": 6, "tests/t_a.py": 3,
             "tests/sub/t_b.py": 9, "docs": 4, "docs/x.md": 3, "docs/a/b/y.md": 5, "docs/readme.txt": 9}
    assert plan(RULES, files, ["docs"]) == ["docs"]
    assert plan(RULES, dict(files, **{"docs/a/b/y.md": 4}), ["docs"]) == []
    # tests/sub/t_b.py does not match tests/*.py; test is not a file -> out of date
    assert plan(RULES, files, ["test"]) == ["test"]
    assert plan(RULES, dict(files, test=8, **{"tests/t_a.py": 9}), ["test"]) == ["test"]
    assert plan(RULES, dict(files, test=8), ["test"]) == []
    assert plan("x: *.none\n", {"x": 1}, []) == []


def test_plan_pattern_goals_and_order():
    rules = "lib/a.o: a.c\nlib/b.o: b.c\nbin: lib/a.o lib/b.o\n"
    files = {"a.c": 2, "b.c": 2, "lib/a.o": 1}
    assert plan(rules, files, ["lib/*.o"]) == ["lib/a.o", "lib/b.o"]
    assert plan(rules, files, ["bin"]) == ["lib/a.o", "lib/b.o", "bin"]
    assert plan(rules, files, ["lib/b.o", "lib/a.o"]) == ["lib/a.o", "lib/b.o"]
    # an existing file without a rule is a valid goal with nothing to do
    assert plan(rules, files, ["a.c"]) == []


def test_plan_only_reachable():
    rules = "a: b\nb: c\nz: missing\n"
    assert plan(rules, {"c": 1}, ["a"]) == ["b", "a"]
    raises(plan, rules, {"c": 1}, ["z"])


def test_plan_errors():
    raises(plan, RULES, {"main.c": 1, "util.c": 1}, ["app"])  # util.h has no rule and is missing
    raises(plan, RULES, {}, ["nothing"])
    raises(plan, RULES, {}, ["no/*.match"])
    e = raises(plan, "a: b\nb: c\nc: a\n", {}, [], exc=CycleError)
    assert e.cycle == ["a", "b", "c", "a"]
    e = raises(plan, "x: src/*\nsrc/gen: x\n", {"src/gen": 1}, ["x"], exc=CycleError)
    assert e.cycle == ["src/gen", "x", "src/gen"]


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
