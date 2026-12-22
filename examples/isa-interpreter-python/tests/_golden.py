"""The expected results (tests/expected, written by regenerate.py) and readable comparisons."""

import json
from pathlib import Path

EXPECTED = Path(__file__).resolve().parent / "expected"


def _load(path):
    case = json.loads(path.read_text())
    case["code"] = [tuple(i) for i in case["code"]]
    case["data"] = {a: v for a, v in case["data"]}
    return case


ALL = [_load(p) for p in sorted(EXPECTED.glob("*.json"))]


def cases(visible, halting=None):
    """The sample programs (visible=True) or the hidden ones; optionally only those that halt.

    Programs that never halt are left out: they have tests of their own, with a time limit.
    """
    return [
        c for c in ALL
        if c["visible"] == visible and (halting is None or (c["final"]["status"] == "halted") == halting)
        and not (c["final"]["error"] or "").startswith("step limit")
    ]


def case(name):
    return next(c for c in ALL if c["name"] == name)


def first_difference(expected, got):
    """Where two traces part, as a short message; None if they match."""
    if isinstance(got, str):
        got = got.splitlines()
    got = list(got)
    for i, (e, g) in enumerate(zip(expected, got), start=1):
        if e != g:
            return f"line {i} differs:\n  expected: {e}\n  got:      {g}"
    if len(got) < len(expected):
        return f"the trace stops after {len(got)} lines; line {len(got) + 1} should be:\n  {expected[len(got)]}"
    if len(got) > len(expected):
        return f"the trace should end after {len(expected)} lines; line {len(expected) + 1} is extra:\n  {got[len(expected)]}"
    return None


def state(machine):
    """A machine's state as plain values (one call per attribute)."""
    mem = list(machine.mem)
    return {
        "status": machine.status, "error": machine.error, "pc": machine.pc, "steps": machine.steps,
        "regs": list(machine.regs), "mem": [[a, v] for a, v in enumerate(mem) if v], "output": list(machine.output),
        "mem_size": len(mem),
    }


def state_difference(expected, got):
    """The first way a machine's final state differs from the expected one, or None."""
    if got["mem_size"] != 256:
        return f"mem should be a list of 256 words, not {got['mem_size']}"
    for key in ("status", "error"):
        if got[key] != expected[key]:
            return f"{key} should be {expected[key]!r}, not {got[key]!r}"
    if got["output"] != expected["output"]:
        return f"the output should be {expected['output']}, not {got['output']}"
    for r, (e, g) in enumerate(zip(expected["regs"], got["regs"])):
        if e != g:
            return f"r{r} should end as {e}, not {g}"
    if len(got["regs"]) != 8:
        return f"there should be 8 registers, not {len(got['regs'])}"
    want, have = dict(map(tuple, expected["mem"])), dict(map(tuple, got["mem"]))
    for a in sorted(set(want) | set(have)):
        if want.get(a, 0) != have.get(a, 0):
            return f"mem[{a}] should end as {want.get(a, 0)}, not {have.get(a, 0)}"
    if got["steps"] != expected["steps"]:
        return f"steps should end as {expected['steps']}, not {got['steps']}"
    if expected["status"] == "error" and got["pc"] != expected["pc"]:
        return f"pc should stay on the instruction that failed, {expected['pc']}, not {got['pc']}"
    return None


def report_difference(expected, got, keys):
    """The keys of a pipeline report that differ, as a message; None if they match."""
    got = dict(got)
    wrong = [f"{k} should be {expected[k]!r}, not {got.get(k)!r}" for k in keys if got.get(k) != expected[k]]
    return "; ".join(wrong) or None
