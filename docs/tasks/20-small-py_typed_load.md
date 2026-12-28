# 20. py_typed_load

Set: 29 small tasks. Language: python. The model writes one file: `solution.py`.

## Prompt

System message:

```
You are an expert software engineer. Reply with the complete contents of the requested file in a single fenced code block. Do not omit any part of the file.
```

User message (the task text, exactly as the model gets it; a `\n` in the task file is a real line break here too):

```markdown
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
```

## What a correct result looks like

- The reply is one fenced code block with the whole `solution.py`.
- Put it in a folder with the files below and run `python3 -s -E test.py`.
- Pass: the last line is `13/13 passed` and the exit code is 0 (the reference solution prints exactly that).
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

- [config-study.md › Per-task discrimination, 29 tasks](../config-study.md#per-task-discrimination-29-tasks)
- [ff-study.md › Step 3: FF smoke on the DeepSeek setups, seed 1](../ff-study.md#step-3-ff-smoke-on-the-deepseek-setups-seed-1)
- [ff-study.md › Smoke follow-up](../ff-study.md#smoke-follow-up)
- [hosted-compare.md › Per task](../hosted-compare.md#per-task)
- [pair-eval-report.md › Per task](../pair-eval-report.md#per-task)
- [pair-eval-report.md › Hidden-test audit (Nov 26)](../pair-eval-report.md#hidden-test-audit-nov-26)

## Test file `test.py`

```python
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Optional

from solution import LoadError, load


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



def test_union_own_path():
    @dataclass
    class A:
        x: list[int] | dict[str, int]

    err(A, {"x": [1, "b"]}, "$.x")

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
