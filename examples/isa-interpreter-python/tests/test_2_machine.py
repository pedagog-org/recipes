"""Part 2: the Machine, one instruction at a time.

Programs here are instruction tuples, so this part doesn't depend on assemble().
"""

from pedagog_pytest import AFTER_END, HIDDEN, VISIBLE, Score, number, rubric_item, timeout, visibility

import minnow
from _golden import case, cases, state, state_difference

HALT = ("halt",)


def run(code, data=None, max_steps=100):
    m = minnow.Machine(code, data or {})
    m.run(max_steps)
    return m


def check_regs(score, code, want, reason, points=1, data=None):
    """Run code, then check the registers in want ({register: value})."""
    with score.check(points=points, reason=reason):
        m = run(code + [HALT], data)
        regs = list(m.regs)
        for r, value in want.items():
            assert regs[r] == value, f"r{r} should be {value}, not {regs[r]}"


@rubric_item("Arithmetic and logic", points=7, id="arithmetic")
@number("2.1")
@visibility(error=VISIBLE)
def test_arithmetic(score: Score):
    check_regs(score, [("li", 1, 7), ("li", 2, -3), ("add", 3, 1, 2), ("sub", 4, 2, 1)], {1: 7, 2: -3, 3: 4, 4: -10},
               "li, add and sub")
    check_regs(score, [("li", 1, 10), ("addi", 2, 1, -25), ("addi", 1, 1, 5)], {1: 15, 2: -15}, "addi")
    check_regs(score, [("li", 1, -6), ("li", 2, 7), ("mul", 3, 1, 2), ("mul", 4, 1, 1)], {3: -42, 4: 36}, "mul")
    check_regs(
        score,
        [("li", 1, 7), ("li", 2, -7), ("li", 3, 2), ("li", 4, -2),
         ("div", 5, 1, 3), ("div", 6, 2, 3), ("div", 7, 1, 4), ("div", 0, 2, 4)],
        {5: 3, 6: -3, 7: -3, 0: 3},
        "div rounds toward zero: 7/2 = 3, -7/2 = -3, 7/-2 = -3, -7/-2 = 3",
        points=1.5,
    )
    check_regs(
        score,
        [("li", 1, 12), ("li", 2, 10), ("and", 3, 1, 2), ("or", 4, 1, 2), ("li", 5, -1), ("li", 6, 255), ("and", 7, 5, 6)],
        {3: 8, 4: 14, 7: 255},
        "and and or",
    )
    check_regs(
        score,
        [("li", 1, 30000), ("add", 2, 1, 1), ("li", 3, -32768), ("addi", 4, 3, -1), ("li", 5, 300), ("mul", 6, 5, 5),
         ("li", 7, -1), ("div", 0, 3, 7), ("sub", 1, 3, 4)],
        {2: -5536, 4: 32767, 6: 24464, 0: -32768, 1: 1},
        "results wrap around to 16 bits",
        points=1.5,
    )


@rubric_item("Memory: lw and sw", points=4, id="memory")
@number("2.2")
@visibility(error=VISIBLE)
def test_memory(score: Score):
    with score.check(points=1, reason="a new machine: 8 registers and 256 words of memory, all 0"):
        m = minnow.Machine([HALT], {})
        regs, mem = list(m.regs), list(m.mem)
        assert regs == [0] * 8, f"the registers should start as eight 0s, not {regs}"
        assert len(mem) == 256 and not any(mem), "mem should start as 256 zeros"
        assert (m.pc, m.steps, m.status, m.error, list(m.output)) == (0, 0, "running", None, []), (
            "a new machine should have pc 0, steps 0, status 'running', error None and no output")
    check_regs(score, [("li", 1, 10), ("lw", 2, 1, 0), ("lw", 3, 1, 2)], {2: 5, 3: -9},
               "lw reads the data the machine started with", data={10: 5, 12: -9})
    with score.check(points=1, reason="sw stores a register at base + offset"):
        m = run([("li", 1, 40), ("li", 2, 123), ("sw", 2, 1, 5), ("lw", 3, 1, 5), HALT])
        mem = list(m.mem)
        assert mem[45] == 123, f"mem[45] should be 123, not {mem[45]}"
        assert m.regs[3] == 123, "lw should read back what sw stored"
    check_regs(score, [("li", 1, 20), ("lw", 2, 1, -5), ("sw", 2, 1, -20), ("lw", 3, 0, 0)], {2: 77, 3: 77},
               "negative offsets, and r0 as an ordinary register", data={15: 77})


@rubric_item("Branches, jmp, out and halt", points=5, id="control")
@number("2.3")
@visibility(error=VISIBLE)
def test_control(score: Score):
    def outputs(code, data=None):
        return list(run(code, data).output)

    with score.check(points=1, reason="beq jumps only when the registers are equal"):
        got = outputs([("li", 1, 4), ("li", 2, 4), ("beq", 1, 2, 4), ("out", 1), ("beq", 1, 0, 6), ("out", 2), HALT])
        assert got == [4], f"the output should be [4], not {got}"
    with score.check(points=1, reason="bne jumps only when they differ"):
        got = outputs([("li", 1, 4), ("li", 2, 4), ("bne", 1, 2, 4), ("out", 1), ("bne", 1, 0, 6), ("out", 2), HALT])
        assert got == [4], f"the output should be [4], not {got}"
    with score.check(points=1, reason="blt compares signed values"):
        got = outputs([("li", 1, -5), ("li", 2, 3), ("blt", 1, 2, 4), ("out", 1), ("blt", 2, 1, 6), ("out", 2), HALT])
        assert got == [3], f"the output should be [3], not {got}"
    with score.check(points=1, reason="jmp always jumps"):
        got = outputs([("li", 1, 1), ("jmp", 3), ("out", 1), ("out", 0), HALT])
        assert got == [0], f"the output should be [0], not {got}"
    with score.check(points=1, reason="halt stops the machine where it is"):
        m = run([("li", 1, 9), ("out", 1), HALT, ("out", 1)])
        got = (m.status, m.pc, m.steps, list(m.output))
        assert got == ("halted", 2, 3, [9]), (
            f"after li, out, halt: (status, pc, steps, output) should be ('halted', 2, 3, [9]), not {got}")


@rubric_item("step() runs one instruction at a time", points=3, id="step")
@number("2.4")
@visibility(error=VISIBLE)
def test_step(score: Score):
    code = [("li", 1, 2), ("addi", 1, 1, -1), ("bne", 1, 0, 1), HALT]
    m = minnow.Machine(code, {})
    # (what the step runs, then pc, steps, status and r1 after it)
    expected = [
        ("li r1, 2", (1, 1, "running", 2)),
        ("addi r1, r1, -1", (2, 2, "running", 1)),
        ("bne r1, r0, 1 (taken)", (1, 3, "running", 1)),
        ("addi r1, r1, -1", (2, 4, "running", 0)),
        ("bne r1, r0, 1 (not taken)", (3, 5, "running", 0)),
        ("halt", (3, 6, "halted", 0)),
    ]
    for i, (what, want) in enumerate(expected, start=1):
        with score.check(points=2 / len(expected), reason=f"step {i}: {what}"):
            m.step()
            got = (m.pc, m.steps, m.status, m.regs[1])
            assert got == want, f"after step {i}, (pc, steps, status, r1) should be {want}, not {got}"
    with score.check(points=1, reason="step() does nothing once the machine has halted"):
        m.step()
        got = (m.pc, m.steps, m.status)
        assert got == (3, 6, "halted"), f"(pc, steps, status) should stay (3, 6, 'halted'), not {got}"


def check_fault(score, code, error, pc, steps, reason, points, data=None):
    """The machine stops with this error, and the faulting instruction changes nothing."""
    with score.check(points=points, reason=reason):
        before = run(code[:steps] + [HALT], data)
        m = run(code, data)
        got = (m.status, m.error)
        assert got == ("error", error), f"(status, error) should be ('error', {error!r}), not {got}"
        assert (m.pc, m.steps) == (pc, steps), f"(pc, steps) should stay ({pc}, {steps}), not {(m.pc, m.steps)}"
        assert list(m.regs) == list(before.regs), "the instruction that failed shouldn't change any register"
        assert list(m.mem) == list(before.mem), "the instruction that failed shouldn't change memory"


@rubric_item("Errors stop the machine", points=4, id="errors")
@number("2.5")
@visibility(error=VISIBLE)
def test_errors(score: Score):
    check_fault(score, [("li", 1, 5), ("li", 3, 8), ("div", 3, 1, 2), HALT],
                "division by zero at pc 2", 2, 2, "division by zero", points=1)
    check_fault(score, [("li", 1, 250), ("lw", 2, 1, 6), HALT],
                "memory address 256 is out of range at pc 1", 1, 1, "lw past the end of memory", points=0.75)
    check_fault(score, [("li", 1, 3), ("li", 2, 9), ("sw", 2, 1, -4), HALT],
                "memory address -1 is out of range at pc 2", 2, 2, "sw below address 0", points=0.75)
    check_fault(score, [("li", 1, 2), ("out", 1)],
                "pc 2 is outside the program", 2, 2, "running off the end without a halt", points=0.75)
    check_fault(score, [("li", 1, 2), ("jmp", 40), HALT],
                "pc 40 is outside the program", 40, 2, "jumping outside the program", points=0.75)


@rubric_item("A step limit stops programs that never halt", points=2, id="step-limit")
@number("2.6")
@visibility(error=VISIBLE)
@timeout(5)
def test_step_limit(score: Score):
    code = case("runaway")["code"]
    with score.check(points=1, reason="run(max_steps=50)"):
        m = minnow.Machine(code, {})
        m.run(max_steps=50)
        got = (m.status, m.error, m.steps)
        assert got == ("error", "step limit of 50 reached", 50), (
            f"(status, error, steps) should be ('error', 'step limit of 50 reached', 50), not {got}")
    with score.check(points=1, reason="run() stops after 10,000 steps by default"):
        m = minnow.Machine(code, {})
        m.run()
        got = (m.status, m.error, m.steps)
        assert got == ("error", "step limit of 10000 reached", 10000), (
            f"(status, error, steps) should be ('error', 'step limit of 10000 reached', 10000), not {got}")


def run_programs(score: Score, programs, points):
    for c in programs:
        with score.check(points=points / len(programs), reason=f"{c['name']}.asm"):
            m = minnow.Machine(c["code"], c["data"])
            m.run(c["max_steps"])
            problem = state_difference(c["final"], state(m))
            assert problem is None, problem


@rubric_item("The sample programs end in the right state", points=2, id="run-samples")
@number("2.7")
@visibility(error=VISIBLE)
def test_sample_programs(score: Score):
    run_programs(score, cases(visible=True), 2)


@rubric_item("More programs end in the right state", points=3, id="run-hidden")
@number("2.8")
@visibility(feedback=AFTER_END, error=HIDDEN)
def test_hidden_programs(score: Score):
    run_programs(score, cases(visible=False), 3)
