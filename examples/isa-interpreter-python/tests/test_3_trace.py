"""Part 3: trace(), one line per instruction run."""

from pedagog_pytest import AFTER_END, HIDDEN, VISIBLE, Score, number, rubric_item, timeout, visibility

import minnow
from _golden import case, cases, first_difference

HALT = ("halt",)


def check_trace(score, code, expected, reason, points=1, data=None, max_steps=100):
    with score.check(points=points, reason=reason):
        problem = first_difference(expected, minnow.trace(code, data or {}, max_steps))
        assert problem is None, problem


@rubric_item("Each line shows the instruction and what it changed", points=6, id="format")
@number("3.1")
@visibility(error=VISIBLE)
def test_format(score: Score):
    check_trace(
        score,
        [("li", 1, 5), ("addi", 2, 1, -7), ("mul", 3, 2, 2), HALT],
        ["0: li r1, 5 | r1=5", "1: addi r2, r1, -7 | r2=-2", "2: mul r3, r2, r2 | r3=4", "3: halt | halted"],
        "register writes", points=1.5,
    )
    check_trace(
        score,
        [("li", 1, 10), ("sw", 1, 1, 2), ("lw", 4, 1, -10), HALT],
        ["0: li r1, 10 | r1=10", "1: sw r1, 2(r1) | mem[12]=10", "2: lw r4, -10(r1) | r4=3", "3: halt | halted"],
        "lw and sw", points=1.5, data={0: 3},
    )
    check_trace(
        score,
        [("li", 1, 1), ("beq", 1, 0, 0), ("blt", 0, 1, 4), ("out", 1), ("jmp", 5), HALT],
        ["0: li r1, 1 | r1=1", "1: beq r1, r0, 0 | not taken", "2: blt r0, r1, 4 | pc=4", "4: jmp 5 | pc=5",
         "5: halt | halted"],
        "branches taken and not taken, and jmp", points=2,
    )
    check_trace(
        score,
        [("li", 6, -12), ("out", 6), HALT],
        ["0: li r6, -12 | r6=-12", "1: out r6 | out -12", "2: halt | halted"],
        "out and halt",
    )


def trace_programs(score: Score, programs, points):
    for c in programs:
        with score.check(points=points / len(programs), reason=f"{c['name']}.asm"):
            problem = first_difference(c["trace"], minnow.trace(c["code"], c["data"], c["max_steps"]))
            assert problem is None, problem


@rubric_item("The sample programs' traces", points=5, id="trace-samples")
@number("3.2")
@visibility(error=VISIBLE)
def test_sample_programs(score: Score):
    trace_programs(score, cases(visible=True), 5)


@rubric_item("More programs' traces", points=6, id="trace-hidden")
@number("3.3")
@visibility(feedback=AFTER_END, error=HIDDEN)
@timeout(20)
def test_hidden_programs(score: Score):
    trace_programs(score, cases(visible=False), 6)


@rubric_item("A trace that ends in an error says so", points=3, id="trace-errors")
@number("3.4")
@visibility(error=VISIBLE)
@timeout(5)
def test_errors(score: Score):
    check_trace(
        score,
        [("li", 1, 8), ("div", 2, 1, 0), HALT],
        ["0: li r1, 8 | r1=8", "error: division by zero at pc 1"],
        "division by zero",
    )
    check_trace(
        score,
        [("li", 1, 2), ("jmp", 9)],
        ["0: li r1, 2 | r1=2", "1: jmp 9 | pc=9", "error: pc 9 is outside the program"],
        "jumping outside the program",
    )
    runaway = case("runaway")
    check_trace(
        score,
        runaway["code"],
        runaway["trace"][:10] + ["error: step limit of 10 reached"],
        "a program that never halts, with max_steps=10",
        max_steps=10,
    )
