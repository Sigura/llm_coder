# 32. py_release

Set: 12 joined tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

````markdown
Write one Python module for a small package-release tool. It consists of four parts; implement all of them in
the same file. The functions of parts 1-3 are tested on their own too, so keep their exact names and
signatures.

## Part 1

Implement npm-style semantic version ranges.

`parse(v: str) -> Version`: SemVer 2.0.0 `MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]`; no leading zeros in numeric
parts or numeric prerelease identifiers; identifiers `[0-9A-Za-z-]+`, non-empty. A leading `v` or `=` is allowed and
ignored. Invalid input raises `ValueError`. `Version` objects must be totally ordered by SemVer precedence (build
metadata ignored; prerelease < release; prerelease identifiers compared numerically when both numeric, numeric <
alphanumeric, ASCII order otherwise, a shorter prefix list is smaller) and `==` must follow precedence too.

`satisfies(version: str, rng: str) -> bool` and `max_satisfying(versions: list[str], rng: str) -> str | None`
(return the original string). Range grammar:
- A range is one or more comparator sets joined by `||`; it matches if any set matches. A set is
  whitespace-separated comparators that must all match. An empty set or `*` matches any release.
- Comparators: `<`, `<=`, `>`, `>=`, `=` or none, followed by a (possibly partial) version.
- Partial versions / X-ranges: `1`, `1.x`, `1.2.*`, `X`. `1.2.x` means `>=1.2.0 <1.3.0`; `1` means `>=1.0.0 <2.0.0`.
  With operators: `>1.2` means `>=1.3.0`, `<=1.2` means `<1.3.0`, `<1.2` means `<1.2.0`, `>=1.2` means `>=1.2.0`.
- Tilde: `~1.2.3` is `>=1.2.3 <1.3.0`; `~1.2` is `>=1.2.0 <1.3.0`; `~1` is `>=1.0.0 <2.0.0`.
- Caret: `^1.2.3` is `>=1.2.3 <2.0.0`; `^0.2.3` is `>=0.2.3 <0.3.0`; `^0.0.3` is `>=0.0.3 <0.0.4`; `^1.2.x` is
  `>=1.2.0 <2.0.0`; `^0.0.x` is `>=0.0.0 <0.1.0`; `^0.x` is `>=0.0.0 <1.0.0`.
- Hyphen: `1.2.3 - 2.3.4` is `>=1.2.3 <=2.3.4`; a partial upper bound is exclusive of the next: `1.2.3 - 2.3` is
  `>=1.2.3 <2.4.0`; a partial lower bound fills zeros.
- Prereleases: a version with a prerelease only satisfies a set if some comparator in that set has a version with the
  same `MAJOR.MINOR.PATCH` and a prerelease (e.g. `1.2.3-alpha.7` satisfies `>1.2.3-alpha.3` but `3.4.5-alpha.9` does
  not), and it must still satisfy all comparators.
- An invalid range raises `ValueError`.

## Part 2

Implement `load(cls, data)` that builds an instance of a (possibly nested) `@dataclass` type `cls` from
JSON-like `data` (dicts, lists, str, int, float, bool, None), validating types from the dataclass field annotations.

Supported annotations: `int`, `float`, `str`, `bool`, `None`, nested dataclasses, `list[T]`, `dict[str, T]`,
`tuple[T, ...]`, `tuple[A, B, C]` (fixed length, from a JSON list), `T | None` / `Optional[T]`, unions like `int | str`
(try members left to right, first that loads wins; if none loads, the error path is the union's own path), and `Literal[...]` values (the value must equal a literal and have the same type). Annotations may be strings because
the module uses `from __future__ import annotations`; resolve them with `typing.get_type_hints`.

Rules:
- `bool` is not accepted for `int` or `float`. An `int` is accepted for `float` and converted to float.
  Nothing else is coerced (no "3" -> 3).
- Missing keys use the field default or default_factory; a missing key without a default is an error.
  Unknown keys are an error.
- On any error raise `LoadError` (define it, subclass of `ValueError`) whose `path` attribute is the location
  as a string, and whose `str()` starts with that path followed by `: `. Path format: `$` for the root, `.name` for a
  field or dict key, `[i]` for list/tuple index, e.g. `$.servers[2].ports[0]`. For a missing field, the path points
  at the missing field (`$.servers[2].host`). For `T | None` with non-null data, report the error from loading `T` (so the path can point deep inside it).
  For unknown keys, the path points at the first unknown key in the
  input dict's order.

## Part 3

Implement `flatten(obj, sep=".") -> dict` and `unflatten(flat: dict, sep=".")`.

`flatten` turns nested dicts and lists into a flat dict with path keys: dict keys are joined with `sep`, list items use
their index (`a.0.b`). Empty dicts and empty lists are kept as leaf values (`{"a": {}}` -> `{"a": {}}`). Any other
value is a leaf. The top-level object must be a dict (else `TypeError`). Keys must be strings that don't contain `sep`
(else `ValueError`). Order: depth-first, in the input's order.

`unflatten` is the inverse: a path segment that is a non-negative integer without leading zeros (`0`, `12`) creates
a list. Lists must be dense: the indices of a list must be exactly `0..n-1` in any input order (else `ValueError`).
Conflicts such as `{"a": 1, "a.b": 2}` raise `ValueError`.

## Part 4: `Manifest` and `resolve`

Define this dataclass in the module (exactly these fields, types and defaults):

```python
@dataclass
class Manifest:
    name: str
    version: str
    dependencies: dict[str, str] = field(default_factory=dict)   # package -> range
    dev: dict[str, str] = field(default_factory=dict)            # package -> range
    private: bool = False
```

Implement `resolve(manifest: dict, available: dict[str, list[str]]) -> dict` using the functions above:

- Build the manifest with `load(Manifest, manifest)`; its `LoadError` propagates unchanged.
- `version` must be a valid SemVer version (`parse`), else `ValueError`.
- For every package in `dependencies`, then in `dev`, pick `max_satisfying(available.get(package, []), range)`.
  If nothing satisfies, raise `ValueError` whose message contains the package name. Invalid ranges raise `ValueError`.
- Return `flatten({"name": ..., "version": ..., "dependencies": {package: chosen}, "dev": {package: chosen}},
  sep="/")`, with packages in manifest order. So an empty `dev` stays as the leaf `"dev": {}`, and a package name
  containing `/` raises `ValueError`.

Environment: Python 3.15 (CPython).
````

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `28/28 passed` and the exit code is 0 (the reference solution prints exactly that).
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
- [joined-failures.md › Second rescore](../joined-failures.md#second-rescore)
- [joined-failures.md › Hidden tests against the task text](../joined-failures.md#hidden-tests-against-the-task-text)
- [joined-failures.md › Python version](../joined-failures.md#python-version)
- [joined-failures.md › Minimal fixes](../joined-failures.md#minimal-fixes)
- [pair-eval-report.md › Joined tasks, seed 1 (Nov 26)](../pair-eval-report.md#joined-tasks-seed-1-nov-26)
- [pair-eval-report.md › Joined tasks 2, seed 1 (Nov 26-27)](../pair-eval-report.md#joined-tasks-2-seed-1-nov-26-27)
- [rounds-study.md › Task by task](../rounds-study.md#task-by-task)
- [rounds-study.md › What kind of failure the new rounds fixed](../rounds-study.md#what-kind-of-failure-the-new-rounds-fixed)
- [rounds-study.md › Task-runs that never improved](../rounds-study.md#task-runs-that-never-improved)
- [rounds-study.md › Setup details](../rounds-study.md#setup-details)
- [rounds-study.md › A3: pointing the model at its least confident lines](../rounds-study.md#a3-pointing-the-model-at-its-least-confident-lines)
- [rounds-study.md › C1-C5: loop experiments (done, Dec 13-15)](../rounds-study.md#c1-c5-loop-experiments-done-dec-13-15)

## Test file `test.py`

```python
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Optional

from solution import LoadError, Manifest, flatten, load, max_satisfying, parse, resolve, satisfies, unflatten


# --- py_semver_range
def test_parse_and_order():
    order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
             "1.0.0-rc.1", "1.0.0", "1.0.1", "1.1.0", "2.0.0"]
    vs = [parse(v) for v in order]
    for a, b in zip(vs, vs[1:]):
        assert a < b and b > a and not a == b
    assert sorted(reversed(vs)) == vs
    assert parse("v1.2.3+build.5") == parse("=1.2.3")
    assert parse("1.0.0-1") < parse("1.0.0-a")
    assert parse("1.0.0-a.b") > parse("1.0.0-a")


def test_parse_invalid():
    for bad in ["1.2", "01.2.3", "1.02.3", "1.2.3-01", "1.2.3-", "1.2.3+", "1.2.3-a..b", "a.b.c", "1.2.3.4", ""]:
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")
    parse("1.2.3-0a")


CASES = [
    ("1.2.3", "1.2.3", True), ("1.2.4", "1.2.3", False), ("1.2.3", "=v1.2.3", True),
    ("1.9.9", "1.x", True), ("2.0.0", "1", False), ("1.2.9", "1.2.*", True), ("1.3.0", "1.2.x", False),
    ("5.0.0", "*", True), ("5.0.0", "", True), ("5.0.0-a", "*", False),
    ("1.3.0", ">1.2", True), ("1.2.9", ">1.2", False), ("1.2.9", "<=1.2", True), ("1.3.0", "<=1.2", False),
    ("1.1.9", "<1.2", True), ("1.2.0", "<1.2", False), ("1.2.0", ">=1.2", True),
    ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False), ("1.2.2", "~1.2.3", False), ("1.9.0", "~1", True),
    ("1.9.9", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("0.2.9", "^0.2.3", True), ("0.3.0", "^0.2.3", False),
    ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False), ("1.9.0", "^1.2.x", True), ("0.0.9", "^0.0.x", True),
    ("0.1.0", "^0.0.x", False), ("0.9.0", "^0.x", True), ("1.0.0", "^0.x", False),
    ("2.3.4", "1.2.3 - 2.3.4", True), ("2.3.5", "1.2.3 - 2.3.4", False), ("2.3.9", "1.2.3 - 2.3", True),
    ("2.4.0", "1.2.3 - 2.3", False), ("1.2.0", "1.2 - 2", True), ("2.9.9", "1.2 - 2", True), ("3.0.0", "1.2 - 2", False),
    ("1.5.0", ">=1.2.3 <1.5.0 || >=2", False), ("2.1.0", ">=1.2.3 <1.5.0 || >=2", True),
    ("1.2.3-alpha.7", ">1.2.3-alpha.3", True), ("3.4.5-alpha.9", ">1.2.3-alpha.3", False),
    ("1.2.3-alpha.2", ">1.2.3-alpha.3", False), ("1.2.3-beta", "^1.2.3-alpha", True), ("1.2.4-beta", "^1.2.3-alpha", False),
    ("1.2.3-alpha.7", ">=1.0.0 <2.0.0", False), ("1.2.3-rc.1", "1.2.3-rc.1 || 9", True),
]


def test_satisfies_table():
    bad = [(v, r, exp) for v, r, exp in CASES if satisfies(v, r) != exp]
    assert not bad, bad


def test_max_satisfying():
    vs = ["1.2.3", "v1.2.4", "1.3.0-beta", "1.3.0", "2.0.0-rc.1", "0.9.0"]
    assert max_satisfying(vs, "~1.2") == "v1.2.4"
    assert max_satisfying(vs, "^1.0.0") == "1.3.0"
    assert max_satisfying(vs, ">=2.0.0-rc.0") == "2.0.0-rc.1"
    assert max_satisfying(vs, ">3") is None


def test_invalid_ranges():
    for bad in [">>1.2.3", "1.2.3 -", "^", "1.2.3 - 2 - 3", "<a"]:
        try:
            satisfies("1.0.0", bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted range {bad!r}")


# --- py_typed_load
@dataclass
class Port:
    number: int
    proto: Literal["tcp", "udp"] = "tcp"


@dataclass
class Server:
    host: str
    ports: list[Port] = field(default_factory=list)
    weight: float = 1.0
    tags: dict[str, str | int] = field(default_factory=dict)
    backup: Optional[Server] = None


@dataclass
class Config:
    name: str
    servers: list[Server]
    version: tuple[int, int, int] = (1, 0, 0)
    flags: tuple[bool, ...] = ()
    enabled: bool = True
    note: str | None = None


def err(cls, data, path):
    try:
        load(cls, data)
    except LoadError as e:
        assert isinstance(e, ValueError)
        assert e.path == path, (e.path, path)
        assert str(e).startswith(path + ": "), str(e)
        return
    raise AssertionError(f"no LoadError, expected at {path}")


GOOD = {
    "name": "web",
    "servers": [
        {"host": "a", "ports": [{"number": 80}, {"number": 53, "proto": "udp"}], "weight": 2},
        {"host": "b", "tags": {"zone": "eu", "rack": 4}, "backup": {"host": "c"}},
    ],
    "version": [2, 1, 0],
    "flags": [True, False],
}


def test_good():
    c = load(Config, GOOD)
    assert c == Config(
        name="web",
        servers=[
            Server("a", [Port(80), Port(53, "udp")], 2.0),
            Server("b", tags={"zone": "eu", "rack": 4}, backup=Server("c")),
        ],
        version=(2, 1, 0),
        flags=(True, False),
    )
    assert isinstance(c.servers[0].weight, float)
    assert isinstance(c.version, tuple) and isinstance(c.flags, tuple)
    assert isinstance(c.servers[1].backup, Server)


def test_defaults_not_shared():
    a = load(Config, {"name": "x", "servers": [{"host": "h"}]})
    b = load(Config, {"name": "y", "servers": [{"host": "h"}]})
    a.servers[0].ports.append(Port(1))
    assert b.servers[0].ports == []


def test_none_optional():
    c = load(Config, {"name": "x", "servers": [], "note": None})
    assert c.note is None


def test_missing_field():
    err(Config, {"name": "x", "servers": [{}, {"host": 1}]}, "$.servers[0].host")


def test_wrong_scalar():
    err(Config, {"name": "x", "servers": [{"host": "a"}, {"host": 1}]}, "$.servers[1].host")
    err(Config, {"name": "x", "servers": [{"host": "a", "ports": [{"number": 1}, {"number": "2"}]}]},
        "$.servers[0].ports[1].number")


def test_bool_not_int():
    err(Config, {"name": "x", "servers": [{"host": "a", "ports": [{"number": True}]}]}, "$.servers[0].ports[0].number")
    err(Config, {"name": "x", "servers": [{"host": "a", "weight": False}]}, "$.servers[0].weight")
    err(Config, {"name": "x", "servers": [], "enabled": 1}, "$.enabled")


def test_literal():
    err(Config, {"name": "x", "servers": [{"host": "a", "ports": [{"number": 1, "proto": "sctp"}]}]},
        "$.servers[0].ports[0].proto")


def test_union_and_dict_key_path():
    err(Config, {"name": "x", "servers": [{"host": "a", "tags": {"ok": 1, "bad": 1.5}}]}, "$.servers[0].tags.bad")


def test_union_order():
    @dataclass
    class U:
        v: int | str
        w: float | int

    u = load(U, {"v": "s", "w": 3})
    assert u.v == "s" and u.w == 3.0 and isinstance(u.w, float)


def test_unknown_key():
    err(Config, {"name": "x", "servers": [], "zzz": 1, "aaa": 2}, "$.zzz")


def test_tuple_fixed_length():
    err(Config, {"name": "x", "servers": [], "version": [1, 2]}, "$.version")
    err(Config, {"name": "x", "servers": [], "version": [1, 2, "3"]}, "$.version[2]")
    err(Config, {"name": "x", "servers": [], "flags": [True, 0]}, "$.flags[1]")


def test_container_types():
    err(Config, {"name": "x", "servers": {"host": "a"}}, "$.servers")
    err(Config, ["x"], "$")
    err(Config, {"name": "x", "servers": [{"host": "a", "backup": {"host": "b", "backup": {"host": 5}}}]},
        "$.servers[0].backup.backup.host")


# --- py_e_flatten
NESTED = {"a": {"b": 1, "c": [10, {"d": None}, []]}, "e": {}, "f": "x"}
FLAT = {"a.b": 1, "a.c.0": 10, "a.c.1.d": None, "a.c.2": [], "e": {}, "f": "x"}


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return
    raise AssertionError(f"{fn.__name__}{args} did not raise {exc.__name__}")


def test_flatten():
    assert flatten(NESTED) == FLAT
    assert list(flatten(NESTED)) == list(FLAT)


def test_sep():
    assert flatten({"a": {"b": [1]}}, sep="/") == {"a/b/0": 1}


def test_unflatten():
    assert unflatten(FLAT) == NESTED
    assert unflatten({"x.1": "b", "x.0": "a"}) == {"x": ["a", "b"]}
    assert unflatten({"x.01": 1}) == {"x": {"01": 1}}


def test_roundtrip():
    obj = {"k": [[1, 2], [{"z": [3]}]], "m": {"n": {"o": True}}}
    assert unflatten(flatten(obj)) == obj


def test_errors():
    raises(TypeError, flatten, [1, 2])
    raises(ValueError, flatten, {"a.b": 1})
    raises(ValueError, unflatten, {"x.0": 1, "x.2": 2})
    raises(ValueError, unflatten, {"a": 1, "a.b": 2})
    raises(ValueError, unflatten, {"a.b": 2, "a": 1})


# --- integration
AVAIL = {"left-pad": ["1.0.0", "1.1.2", "1.3.0", "2.0.0-beta.1", "2.0.0"], "chalk": ["4.1.0", "5.0.0", "5.3.0"],
         "jest": ["29.0.0", "29.7.0", "30.0.0-rc.1"]}


def test_resolve_basic():
    r = resolve({"name": "app", "version": "1.0.0", "dependencies": {"left-pad": "^1.1.0", "chalk": "<5"},
                 "dev": {"jest": "~29"}}, AVAIL)
    assert r == {"name": "app", "version": "1.0.0", "dependencies/left-pad": "1.3.0", "dependencies/chalk": "4.1.0",
                 "dev/jest": "29.7.0"}
    assert list(r) == ["name", "version", "dependencies/left-pad", "dependencies/chalk", "dev/jest"]


def test_resolve_empty_sections():
    r = resolve({"name": "lib", "version": "v0.1.0-rc.1+build.5"}, AVAIL)
    assert r == {"name": "lib", "version": "v0.1.0-rc.1+build.5", "dependencies": {}, "dev": {}}


def test_resolve_prerelease_rules():
    r = resolve({"name": "a", "version": "1.0.0", "dependencies": {"left-pad": ">=2.0.0-beta.0 <2.0.0"}}, AVAIL)
    assert r["dependencies/left-pad"] == "2.0.0-beta.1"
    r = resolve({"name": "a", "version": "1.0.0", "dependencies": {"jest": "*"}}, AVAIL)
    assert r["dependencies/jest"] == "29.7.0"


def test_resolve_load_errors():
    for data, path in [({"name": "a"}, "$.version"), ({"name": "a", "version": "1.0.0", "private": 1}, "$.private"),
                       ({"name": "a", "version": "1.0.0", "dev": {"jest": 29}}, "$.dev.jest"),
                       ({"name": "a", "version": "1.0.0", "license": "MIT"}, "$.license")]:
        try:
            resolve(data, AVAIL)
        except LoadError as e:
            assert e.path == path, (e.path, path)
            continue
        raise AssertionError(f"no LoadError for {data}")


def test_resolve_value_errors():
    cases = [({"name": "a", "version": "1.0"}, None), ({"name": "a", "version": "1.0.0", "dependencies": {"chalk": "^6"}}, "chalk"),
             ({"name": "a", "version": "1.0.0", "dev": {"nope": "*"}}, "nope"),
             ({"name": "a", "version": "1.0.0", "dependencies": {"chalk": "^^5"}}, None),
             ({"name": "a", "version": "1.0.0", "dependencies": {"@x/y": "*"}}, None)]
    for data, word in cases:
        try:
            resolve(data, {**AVAIL, "@x/y": ["1.0.0"]})
        except LoadError:
            raise AssertionError(f"LoadError for {data}")
        except ValueError as e:
            assert word is None or word in str(e), (word, str(e))
            continue
        raise AssertionError(f"no ValueError for {data}")


def test_manifest_dataclass():
    m = load(Manifest, {"name": "a", "version": "1.0.0"})
    assert (m.dependencies, m.dev, m.private) == ({}, {}, False)
    assert load(Manifest, {"name": "b", "version": "1.0.0"}).dev is not m.dev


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
