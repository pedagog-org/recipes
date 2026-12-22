"""Minnow: a tiny 16-bit machine, its assembler and its pipeline.

Your work goes in the parts marked Part 1 to Part 4 (and, if you like, the
extra credit). The README explains each one. Run a program with

    python3 minnow.py run programs/countdown.asm

and check your work against the sample programs with python3 check.py.
"""

import sys

# ---- Given: the machine's constants and two helpers -------------------------

NUM_REGS = 8
MEM_SIZE = 256
WORD_MIN, WORD_MAX = -32768, 32767

OPCODES = {
    "halt": 0, "li": 1, "add": 2, "sub": 3, "mul": 4, "div": 5, "and": 6, "or": 7,
    "addi": 8, "lw": 9, "sw": 10, "beq": 11, "bne": 12, "blt": 13, "jmp": 14, "out": 15,
}


def wrap16(value):
    """Wrap any integer into Minnow's 16-bit range, -32768 to 32767."""
    return (value + 0x8000) % 0x10000 - 0x8000


def format_instr(instr):
    """The assembly text for an instruction tuple, e.g. ("lw", 1, 2, 4) -> "lw r1, 4(r2)"."""
    op, *args = instr
    if op in ("lw", "sw"):
        return f"{op} r{args[0]}, {args[2]}(r{args[1]})"
    if op in ("beq", "bne", "blt"):
        return f"{op} r{args[0]}, r{args[1]}, {args[2]}"
    if op in ("li", "addi"):
        regs = ", ".join(f"r{a}" for a in args[:-1])
        return f"{op} {regs}, {args[-1]}"
    if op == "jmp":
        return f"jmp {args[0]}"
    if not args:
        return op
    return f"{op} " + ", ".join(f"r{a}" for a in args)


# ---- Part 1: assemble and decode ---------------------------------------------

def assemble(source):
    """Turn assembly text into (code, data).

    code is a list of instruction tuples, e.g. [("li", 1, 5), ("out", 1), ("halt",)].
    data is a dict {address: value} from the program's .data lines.
    Raise ValueError("line N: ...") for the first mistake, N counting from 1.
    """
    raise NotImplementedError("Part 1: assemble()")


def decode(word):
    """Turn one 32-bit machine word into an instruction tuple.

    Raise ValueError if a bit the instruction doesn't use is set.
    """
    raise NotImplementedError("Part 1: decode()")


# ---- Part 2: the machine ------------------------------------------------------

class Machine:
    def __init__(self, code, data=None):
        """A fresh machine, ready to run code (a list of instruction tuples).

        It needs these attributes (the tests read them):
          regs    a list of 8 ints, all 0
          mem     a list of 256 ints, all 0 except what data ({address: value}) says
          pc      0, the index into code of the next instruction
          steps   0, how many instructions have run
          output  an empty list; out appends to it
          status  "running", then "halted" or "error"
          error   None, or the error's message once status is "error"
        """
        raise NotImplementedError("Part 2: Machine")

    def step(self):
        """Run the one instruction at pc. Do nothing if the machine has stopped."""
        raise NotImplementedError("Part 2: Machine.step()")

    def run(self, max_steps=10_000):
        """Step until the machine stops, or has run max_steps instructions. Return the status."""
        raise NotImplementedError("Part 2: Machine.run()")


# ---- Part 3: the trace ------------------------------------------------------------

def trace(code, data=None, max_steps=10_000):
    """Run a program and return its trace: a list of lines like "3: add r1, r2, r3 | r1=7"."""
    raise NotImplementedError("Part 3: trace()")


# ---- Part 4: the in-order pipeline --------------------------------------------------

def pipeline(code, data=None, max_steps=10_000):
    """Run a program and count its cycles on the five-stage pipeline.

    Returns {"status": "halted", "instructions": ..., "cycles": ...,
             "load_use": ..., "mul_div": ..., "branches": ...},
    or {"status": "error", "error": <the machine's error>} if it doesn't halt.
    """
    raise NotImplementedError("Part 4: pipeline()")


# ---- Extra credit: out of order ------------------------------------------------------

def out_of_order(code, data=None, max_steps=10_000):
    """Optional. Cycles on the out-of-order core.

    Returns {"status": "halted", "cycles": ..., "saved": ..., "start": [...]},
    or {"status": "error", "error": ...} like pipeline().
    """
    raise NotImplementedError("Extra credit: out_of_order()")


# ---- Given: the command line ----------------------------------------------------------

def load(path):
    """(code, data) from a .asm file, or from a .hex file of machine words."""
    with open(path) as f:
        text = f.read()
    if path.endswith(".hex"):
        words = [line.split("#", 1)[0].strip() for line in text.splitlines()]
        return [decode(int(w, 16)) for w in words if w], {}
    return assemble(text)


def main(argv):
    usage = "usage: python3 minnow.py run|trace|cycles PROGRAM [MAX_STEPS]"
    if len(argv) not in (2, 3) or argv[0] not in ("run", "trace", "cycles"):
        print(usage)
        return 2
    command, path = argv[0], argv[1]
    max_steps = int(argv[2]) if len(argv) == 3 else 10_000
    code, data = load(path)
    if command == "trace":
        print("\n".join(trace(code, data, max_steps)))
    elif command == "run":
        m = Machine(code, data)
        status = m.run(max_steps)
        print(f"status: {status}" + (f" ({m.error})" if m.error else "") + f" after {m.steps} steps")
        print("output:", " ".join(str(v) for v in m.output) or "(none)")
        print("registers:", " ".join(f"r{i}={v}" for i, v in enumerate(m.regs)))
        used = [f"[{a}]={v}" for a, v in enumerate(m.mem) if v]
        print("memory:", " ".join(used) or "(all zero)")
    else:
        for name, report in (("in order", pipeline), ("out of order", out_of_order)):
            try:
                print(f"{name}: {report(code, data, max_steps)}")
            except NotImplementedError:
                print(f"{name}: not written yet")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except NotImplementedError as e:
        sys.exit(f"{e} isn't written yet")
