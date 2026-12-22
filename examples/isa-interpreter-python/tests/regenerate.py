"""Regenerate the expected results from the reference solution.

Run after adding or changing a program (`python3 tests/regenerate.py` from the
example's folder). Programs in starter/programs are visible to students; those
in tests/programs are hidden. For each it writes tests/expected/<name>.json,
and for the visible ones starter/programs/<name>.trace and
starter/programs/expected.json, which the starter's check.py reads.
"""

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in solution/
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "solution"))

import minnow  # noqa: E402  (the reference solution)

MAX_STEPS = 1000
HEX_SAMPLES = ["countdown"]


def dump(value, indent=0):
    """JSON with one line per dict entry or list element, and short lists inline."""
    pad = " " * (indent + 1)
    if isinstance(value, dict) and value:
        body = ",\n".join(f"{pad}{json.dumps(k)}: {dump(v, indent + 1)}" for k, v in value.items())
        return "{\n" + body + "\n" + " " * indent + "}"
    if isinstance(value, list) and any(isinstance(v, (list, tuple, dict)) or isinstance(v, str) for v in value):
        body = ",\n".join(pad + dump(v, indent + 1) for v in value)
        return "[\n" + body + "\n" + " " * indent + "]"
    return json.dumps(value)


def encode(instr):
    """The 32-bit word for an instruction tuple (the README's encoding)."""
    op, *args = instr
    a = b = c = imm = 0
    if op == "li":
        a, imm = args
    elif op in ("add", "sub", "mul", "div", "and", "or"):
        a, b, c = args
    elif op in ("addi", "lw", "sw", "beq", "bne", "blt"):
        a, b, imm = args
    elif op == "jmp":
        (imm,) = args
    elif op == "out":
        (a,) = args
    return minnow.OPCODES[op] << 28 | a << 25 | b << 22 | c << 19 | (imm & 0xFFFF)


def expected(name, source, visible):
    code, data = minnow.assemble(source)
    m = minnow.Machine(code, data)
    m.run(MAX_STEPS)
    pipe = minnow.pipeline(code, data, MAX_STEPS)
    if pipe["status"] == "halted":
        # The in-order recurrence and the bubble count must agree.
        _, stream = minnow._executed(code, data, MAX_STEPS)
        _, wb = minnow._timing(stream, in_order=True)
        assert wb[-1] == pipe["cycles"], f"{name}: {wb[-1]} != {pipe['cycles']}"
    words = [encode(i) for i in code]
    assert [minnow.decode(w) for w in words] == code, name
    return {
        "name": name,
        "visible": visible,
        "source": source,
        "max_steps": MAX_STEPS,
        "code": code,
        "data": sorted(data.items()),
        "words": words,
        "final": {
            "status": m.status, "error": m.error, "pc": m.pc, "steps": m.steps,
            "regs": m.regs, "mem": [[a, v] for a, v in enumerate(m.mem) if v], "output": m.output,
        },
        "trace": minnow.trace(code, data, MAX_STEPS),
        "pipeline": pipe,
        "out_of_order": minnow.out_of_order(code, data, MAX_STEPS),
    }


def main():
    out = HERE / "expected"
    out.mkdir(exist_ok=True)
    for old in out.glob("*.json"):
        old.unlink()
    starter = ROOT / "starter" / "programs"
    for old in starter.glob("*.trace"):
        old.unlink()
    for old in starter.glob("*.hex"):
        old.unlink()
    for_students = {}
    for folder, visible in ((starter, True), (HERE / "programs", False)):
        for path in sorted(folder.glob("*.asm")):
            case = expected(path.stem, path.read_text(), visible)
            (out / f"{path.stem}.json").write_text(dump(case) + "\n")
            if visible:
                (starter / f"{path.stem}.trace").write_text("\n".join(case["trace"]) + "\n")
                for_students[path.stem] = {k: case[k] for k in ("code", "data", "final", "pipeline", "out_of_order")}
            if path.stem in HEX_SAMPLES:
                lines = [f"{w:08x}    # {minnow.format_instr(i)}" for w, i in zip(case["words"], case["code"])]
                (starter / f"{path.stem}.hex").write_text("\n".join(lines) + "\n")
            print(f"{path.stem:10} {case['final']['status']:7} {case['final']['steps']:4} steps  "
                  f"{case['pipeline'].get('cycles', '-')} / {case['out_of_order'].get('cycles', '-')} cycles")
    (starter / "expected.json").write_text(dump(for_students) + "\n")


if __name__ == "__main__":
    main()
