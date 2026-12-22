"""Minnow: a tiny 16-bit machine, its assembler and its pipeline (reference solution)."""

import re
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

THREE_REG = {"add", "sub", "mul", "div", "and", "or"}
BRANCHES = {"beq", "bne", "blt"}
LABEL = re.compile(r"([A-Za-z_]\w*)\s*:(.*)")
NUMBER = re.compile(r"-?(0[xX][0-9a-fA-F]+|\d+)")
MEMORY = re.compile(r"(\S+?)\s*\(\s*(\S+?)\s*\)")


def _number(text, low, high, what):
    if not NUMBER.fullmatch(text):
        raise ValueError(f"{text!r} isn't a number")
    negative = text.startswith("-")
    digits = text.lstrip("-")
    value = int(digits, 16) if digits[:2].lower() == "0x" else int(digits)
    value = -value if negative else value
    if not low <= value <= high:
        raise ValueError(f"{what} {value} is out of range ({low} to {high})")
    return value


def _register(text):
    m = re.fullmatch(r"[rR]([0-7])", text)
    if not m:
        raise ValueError(f"{text!r} isn't a register (r0 to r7)")
    return int(m.group(1))


def _operands(op, args, labels):
    """The tuple for one instruction; labels maps each name to its index."""

    def expect(n):
        if len(args) != n:
            raise ValueError(f"{op} takes {n} operand{'s' if n != 1 else ''}, not {len(args)}")

    def target(text):
        if NUMBER.fullmatch(text):
            return _number(text, 0, WORD_MAX, "target")
        if text not in labels:
            raise ValueError(f"no label called {text!r}")
        return labels[text]

    def memory(text):
        m = MEMORY.fullmatch(text)
        if not m:
            raise ValueError(f"{text!r} isn't a memory operand like 4(r2)")
        return _register(m.group(2)), _number(m.group(1), WORD_MIN, WORD_MAX, "offset")

    if op == "halt":
        expect(0)
        return ("halt",)
    if op == "li":
        expect(2)
        return ("li", _register(args[0]), _number(args[1], WORD_MIN, WORD_MAX, "immediate"))
    if op in THREE_REG:
        expect(3)
        return (op, *(_register(a) for a in args))
    if op == "addi":
        expect(3)
        return ("addi", _register(args[0]), _register(args[1]), _number(args[2], WORD_MIN, WORD_MAX, "immediate"))
    if op in ("lw", "sw"):
        expect(2)
        return (op, _register(args[0]), *memory(args[1]))
    if op in BRANCHES:
        expect(3)
        return (op, _register(args[0]), _register(args[1]), target(args[2]))
    if op == "jmp":
        expect(1)
        return ("jmp", target(args[0]))
    if op == "out":
        expect(1)
        return ("out", _register(args[0]))
    raise ValueError(f"unknown instruction {op!r}")


def _data(line, rest, data):
    addr_text, colon, values = rest.partition(":")
    if not colon or not values.strip():
        raise ValueError(f"line {line}: write .data as '.data <address>: <value>, <value>, ...'")
    try:
        addr = _number(addr_text.strip(), 0, MEM_SIZE - 1, "address")
        words = [_number(v.strip(), WORD_MIN, WORD_MAX, "value") for v in values.split(",")]
        if addr + len(words) > MEM_SIZE:
            raise ValueError(f"the values run past address {MEM_SIZE - 1}")
    except ValueError as e:
        raise ValueError(f"line {line}: {e}") from None
    for i, w in enumerate(words):
        data[addr + i] = w


def assemble(source):
    """Assembly text -> (code, data): a list of instruction tuples and {address: value}."""
    labels, pending, data = {}, [], {}
    for line, raw in enumerate(source.splitlines(), start=1):
        text = raw.split("#", 1)[0].strip()
        while (m := LABEL.match(text)):
            name, text = m.group(1), m.group(2).strip()
            if name in labels:
                raise ValueError(f"line {line}: the label {name!r} is already defined")
            labels[name] = len(pending)
        if not text:
            continue
        op, _, rest = text.partition(" ")
        if op == ".data":
            _data(line, rest, data)
            continue
        args = [a.strip() for a in rest.split(",")] if rest.strip() else []
        if any(not a for a in args):
            raise ValueError(f"line {line}: an operand is missing")
        pending.append((line, op.lower(), args))
    code = []
    for line, op, args in pending:
        try:
            code.append(_operands(op, args, labels))
        except ValueError as e:
            raise ValueError(f"line {line}: {e}") from None
    return code, data


NAMES = {code: name for name, code in OPCODES.items()}


def decode(word):
    """One 32-bit machine word -> an instruction tuple."""
    if not 0 <= word <= 0xFFFFFFFF:
        raise ValueError(f"{word} isn't a 32-bit word")
    op = NAMES[word >> 28]
    a, b, c = (word >> 25) & 7, (word >> 22) & 7, (word >> 19) & 7
    spare = (word >> 16) & 7
    imm = wrap16(word & 0xFFFF)
    if op == "halt":
        fields, instr = (a, b, c, imm), ("halt",)
    elif op in ("li", "out"):
        fields = (b, c) if op == "li" else (b, c, imm)
        instr = ("li", a, imm) if op == "li" else ("out", a)
    elif op in THREE_REG:
        fields, instr = (imm,), (op, a, b, c)
    elif op == "jmp":
        fields, instr = (a, b, c), ("jmp", imm)
    else:  # addi, lw, sw and the branches use A, B and the immediate
        fields, instr = (c,), (op, a, b, imm)
    if spare or any(fields):
        raise ValueError(f"{word:#010x}: bits that {op} doesn't use must be 0")
    return instr


# ---- Part 2: the machine ------------------------------------------------------

class Fault(Exception):
    """An instruction that can't run; the machine stops with its message."""


class Machine:
    def __init__(self, code, data=None):
        self.code = [tuple(i) for i in code]
        self.regs = [0] * NUM_REGS
        self.mem = [0] * MEM_SIZE
        for addr, value in (data or {}).items():
            self.mem[addr] = value
        self.pc = 0
        self.steps = 0
        self.output = []
        self.status = "running"
        self.error = None
        self._taken = False

    def _address(self, base, offset):
        addr = self.regs[base] + offset
        if not 0 <= addr < MEM_SIZE:
            raise Fault(f"memory address {addr} is out of range at pc {self.pc}")
        return addr

    def _execute(self, instr):
        """Run one instruction; returns its trace effect. Nothing changes if it faults."""
        op, *args = instr
        r, nxt = self.regs, self.pc + 1
        self._taken = False
        if op == "halt":
            self.status = "halted"
            nxt = self.pc
            effect = "halted"
        elif op == "li":
            r[args[0]] = args[1]
            effect = f"r{args[0]}={args[1]}"
        elif op in THREE_REG or op == "addi":
            d, s, t = args
            x, y = r[s], (t if op == "addi" else r[t])
            if op == "div":
                if y == 0:
                    raise Fault(f"division by zero at pc {self.pc}")
                q = abs(x) // abs(y)
                value = q if (x < 0) == (y < 0) else -q
            else:
                value = {"add": x + y, "addi": x + y, "sub": x - y, "mul": x * y,
                         "and": x & y, "or": x | y}[op]
            r[d] = wrap16(value)
            effect = f"r{d}={r[d]}"
        elif op == "lw":
            addr = self._address(args[1], args[2])
            r[args[0]] = self.mem[addr]
            effect = f"r{args[0]}={r[args[0]]}"
        elif op == "sw":
            addr = self._address(args[1], args[2])
            self.mem[addr] = r[args[0]]
            effect = f"mem[{addr}]={r[args[0]]}"
        elif op in BRANCHES or op == "jmp":
            if op == "jmp":
                taken = True
            else:
                x, y = r[args[0]], r[args[1]]
                taken = {"beq": x == y, "bne": x != y, "blt": x < y}[op]
            if taken:
                nxt = args[-1]
                self._taken = True
            effect = f"pc={nxt}" if taken else "not taken"
        elif op == "out":
            self.output.append(r[args[0]])
            effect = f"out {r[args[0]]}"
        else:
            raise Fault(f"unknown instruction {op!r} at pc {self.pc}")
        self.pc = nxt
        return effect

    def step(self):
        """Run the instruction at pc. Does nothing once the machine has stopped."""
        if self.status != "running":
            return None
        try:
            if not 0 <= self.pc < len(self.code):
                raise Fault(f"pc {self.pc} is outside the program")
            effect = self._execute(self.code[self.pc])
        except Fault as e:
            self.status, self.error = "error", str(e)
            return None
        self.steps += 1
        return effect

    def run(self, max_steps=10_000):
        """Step until the machine halts or faults, or has run max_steps instructions."""
        while self.status == "running":
            if self.steps >= max_steps:
                self.status, self.error = "error", f"step limit of {max_steps} reached"
                break
            self.step()
        return self.status


# ---- Part 3: the trace ------------------------------------------------------------

def trace(code, data=None, max_steps=10_000):
    """One line per instruction run, then an error line if the run ended in one."""
    m = Machine(code, data)
    lines = []
    while m.status == "running":
        if m.steps >= max_steps:
            m.run(max_steps)
            break
        pc = m.pc
        effect = m.step()
        if effect is not None:
            lines.append(f"{pc}: {format_instr(m.code[pc])} | {effect}")
    if m.status == "error":
        lines.append(f"error: {m.error}")
    return lines


# ---- Part 4: the in-order pipeline --------------------------------------------------

def reads(instr):
    op, *args = instr
    if op in THREE_REG:
        return {args[1], args[2]}
    if op in ("addi", "lw"):
        return {args[1]}
    if op == "sw" or op in BRANCHES:
        return {args[0], args[1]}
    if op == "out":
        return {args[0]}
    return set()


def writes(instr):
    op, *args = instr
    if op in THREE_REG or op in ("li", "addi", "lw"):
        return args[0]
    return None


def _executed(code, data, max_steps):
    """The machine after running, and each instruction it ran with whether it jumped."""
    m = Machine(code, data)
    stream = []
    while m.status == "running":
        if m.steps >= max_steps:
            m.run(max_steps)
            break
        pc = m.pc
        if m.step() is not None:
            stream.append((m.code[pc], m._taken))
    return m, stream


def pipeline(code, data=None, max_steps=10_000):
    """Cycles on the in-order five-stage pipeline, with the bubbles by cause."""
    m, stream = _executed(code, data, max_steps)
    if m.status != "halted":
        return {"status": m.status, "error": m.error}
    load_use = sum(
        1 for (prev, _), (instr, _) in zip(stream, stream[1:])
        if prev[0] == "lw" and prev[1] in reads(instr)
    )
    mul_div = 2 * sum(1 for instr, _ in stream if instr[0] in ("mul", "div"))
    branches = 2 * sum(1 for _, taken in stream[:-1] if taken)
    n = len(stream)
    return {
        "status": "halted", "instructions": n, "cycles": n + 4 + load_use + mul_div + branches,
        "load_use": load_use, "mul_div": mul_div, "branches": branches,
    }


# ---- Extra credit: out of order ------------------------------------------------------

ROB_SIZE = 8


def _timing(stream, in_order):
    """Start and write-back cycles of each instruction (the rules in the README)."""
    start, wb = [], []
    ready = [0] * NUM_REGS
    last_muldiv = last_mem = None
    front = 3
    for i, (instr, _) in enumerate(stream):
        op = instr[0]
        occupy = 3 if op in ("mul", "div") else 1
        latency = {"lw": 2, "mul": 3, "div": 3}.get(op, 1)
        if i > 0:
            front += 1
            if stream[i - 1][1]:
                front = max(front, start[i - 1] + 3)
        s = max([front] + [ready[r] for r in reads(instr)])
        if op in ("mul", "div") and last_muldiv is not None:
            s = max(s, start[last_muldiv] + 3)
        if op in ("lw", "sw") and last_mem is not None:
            s = max(s, start[last_mem] + 1)
        if i >= ROB_SIZE:
            s = max(s, wb[i - ROB_SIZE] + 1)
        if in_order and i > 0:
            prev = stream[i - 1][0][0]
            s = max(s, start[i - 1] + (3 if prev in ("mul", "div") else 1))
        start.append(s)
        wb.append(max(s + occupy + 1, wb[-1] if wb else 0))
        if (d := writes(instr)) is not None:
            ready[d] = s + latency
        if op in ("mul", "div"):
            last_muldiv = i
        if op in ("lw", "sw"):
            last_mem = i
    return start, wb


def out_of_order(code, data=None, max_steps=10_000):
    """Cycles on the out-of-order core, the cycles it saves, and each instruction's start."""
    m, stream = _executed(code, data, max_steps)
    if m.status != "halted":
        return {"status": m.status, "error": m.error}
    start, wb = _timing(stream, in_order=False)
    in_order = pipeline(code, data, max_steps)["cycles"]
    return {"status": "halted", "cycles": wb[-1], "saved": in_order - wb[-1], "start": start}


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
