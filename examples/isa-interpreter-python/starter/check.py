"""Check minnow.py against the sample programs in programs/.

    python3 check.py         every part
    python3 check.py 3       one part: 1, 2, 3, 4 or ec

The graders run these programs and more, so passing here is a good sign, not
a guarantee. Each failure shows the first thing that differs.
"""

import json
import sys
from pathlib import Path

import minnow

PROGRAMS = Path(__file__).resolve().parent / "programs"
MAX_STEPS = 1000


def first_difference(expected, got):
    for i, (e, g) in enumerate(zip(expected, got), start=1):
        if e != g:
            return f"line {i} differs:\n      expected: {e}\n      got:      {g}"
    if len(got) != len(expected):
        return f"{len(got)} lines, expected {len(expected)}"
    return None


def check_assemble(name, case):
    code, data = minnow.assemble((PROGRAMS / f"{name}.asm").read_text())
    code = [list(i) for i in code]
    for i, (want, got) in enumerate(zip(case["code"], code)):
        if want != got:
            return f"instruction {i} should be {tuple(want)}, not {tuple(got)}"
    if len(code) != len(case["code"]):
        return f"{len(code)} instructions, expected {len(case['code'])}"
    if dict(data) != case["data"]:
        return f"data should be {case['data']}, not {dict(data)}"
    hex_file = PROGRAMS / f"{name}.hex"
    if hex_file.exists():
        words = [line.split("#")[0].strip() for line in hex_file.read_text().splitlines()]
        decoded = [list(minnow.decode(int(w, 16))) for w in words if w]
        if decoded != case["code"]:
            return f"decoding {name}.hex doesn't give the same instructions"
    return None


def check_machine(name, case):
    m = minnow.Machine(case["code"], case["data"])
    m.run(MAX_STEPS)
    want = case["final"]
    for key in ("status", "error", "output", "regs", "steps"):
        got = getattr(m, key)
        if got != want[key]:
            return f"{key} should end as {want[key]!r}, not {got!r}"
    mem = {a: v for a, v in enumerate(m.mem) if v}
    if mem != {a: v for a, v in want["mem"]}:
        return f"memory should end as {dict(want['mem'])} (the non-zero words), not {mem}"
    return None


def check_trace(name, case):
    expected = (PROGRAMS / f"{name}.trace").read_text().splitlines()
    return first_difference(expected, list(minnow.trace(case["code"], case["data"], MAX_STEPS)))


def check_report(function, key):
    def check(name, case):
        got = dict(function(case["code"], case["data"], MAX_STEPS))
        wrong = [f"{k} should be {v!r}, not {got.get(k)!r}" for k, v in case[key].items() if got.get(k) != v]
        return "; ".join(wrong) or None
    return check


PARTS = {
    "1": ("Part 1, assemble and decode", check_assemble),
    "2": ("Part 2, the machine", check_machine),
    "3": ("Part 3, the trace", check_trace),
    "4": ("Part 4, the pipeline", check_report(minnow.pipeline, "pipeline")),
    "ec": ("Extra credit, out of order", check_report(minnow.out_of_order, "out_of_order")),
}


def main(which):
    cases = json.loads((PROGRAMS / "expected.json").read_text())
    for case in cases.values():
        case["data"] = {a: v for a, v in case["data"]}
    for part in which:
        title, check = PARTS[part]
        results = []
        for name, case in cases.items():
            try:
                results.append((name, check(name, case)))
            except NotImplementedError:
                print(f"{title}: not started")
                break
            except Exception as e:  # show the student's own error, and carry on
                results.append((name, f"raised {type(e).__name__}: {e}"))
        else:
            passed = sum(problem is None for _, problem in results)
            print(f"{title}: {passed}/{len(results)} programs")
            for name, problem in results:
                if problem:
                    print(f"  {name}.asm: {problem}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if any(a not in PARTS for a in args):
        print(__doc__)
        sys.exit(2)
    main(args or list(PARTS))
