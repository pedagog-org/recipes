"""Part 4: pipeline(), cycles on the in-order five-stage pipeline."""

from pedagog_pytest import AFTER_END, HIDDEN, VISIBLE, Score, number, rubric_item, timeout, visibility

import minnow
from _golden import case, cases, report_difference

HALT = ("halt",)
KEYS = ("status", "instructions", "cycles", "load_use", "mul_div", "branches")


def report(instructions, cycles, load_use=0, mul_div=0, branches=0):
    return {"status": "halted", "instructions": instructions, "cycles": cycles,
            "load_use": load_use, "mul_div": mul_div, "branches": branches}


def check_report(score, code, expected, reason, points=1, data=None):
    with score.check(points=points, reason=reason):
        problem = report_difference(expected, minnow.pipeline(code, data or {}), KEYS)
        assert problem is None, problem


@rubric_item("Straight-line code: one instruction per cycle, plus 4 to fill the pipeline", points=5, id="straight")
@number("4.1")
@visibility(error=VISIBLE)
def test_straight_line(score: Score):
    check_report(score, [HALT], report(1, 5), "halt on its own takes 5 cycles", points=1.5)
    check_report(
        score,
        [("li", 1, 1), ("li", 2, 2), ("li", 3, 3), ("addi", 4, 1, 1), ("add", 5, 2, 3), ("or", 6, 1, 2), HALT],
        report(7, 11), "seven instructions with no hazards", points=2,
    )
    check_report(
        score,
        [("li", 1, 1), ("addi", 1, 1, 1), ("add", 2, 1, 1), ("sub", 3, 2, 1), ("out", 3), HALT],
        report(6, 10), "a chain of dependent ALU instructions doesn't wait (forwarding)", points=1.5,
    )


@rubric_item("Load-use hazards", points=6, id="load-use")
@number("4.2")
@visibility(error=VISIBLE)
def test_load_use(score: Score):
    data = {10: 11, 11: 4}
    check_report(score, [("li", 1, 10), ("lw", 2, 1, 0), ("add", 3, 2, 2), HALT], report(4, 9, load_use=1),
                 "an instruction that uses a loaded value right away waits 1 cycle", points=2, data=data)
    check_report(score, [("li", 1, 10), ("lw", 2, 1, 0), ("li", 4, 1), ("add", 3, 2, 4), HALT], report(5, 9),
                 "one instruction in between hides the hazard", points=1.5, data=data)
    check_report(score, [("li", 1, 10), ("lw", 2, 1, 0), ("lw", 3, 2, 0), ("sw", 3, 1, 1), HALT],
                 report(5, 11, load_use=2), "lw's base register and sw's value count as reads", points=1.5, data=data)
    check_report(score, [("li", 1, 10), ("lw", 2, 1, 0), ("li", 2, 5), ("out", 2), HALT], report(5, 9),
                 "writing the loaded register isn't reading it", points=1, data=data)


@rubric_item("mul and div take 3 cycles in Execute", points=4, id="mul-div")
@number("4.3")
@visibility(error=VISIBLE)
def test_mul_div(score: Score):
    check_report(score, [("li", 1, 6), ("li", 2, 3), ("mul", 3, 1, 2), HALT], report(4, 10, mul_div=2),
                 "one mul adds 2 cycles", points=2)
    check_report(score, [("li", 1, 6), ("li", 2, 3), ("mul", 3, 1, 2), ("div", 4, 1, 2), ("out", 4), HALT],
                 report(6, 14, mul_div=4), "a mul and a div add 4", points=2)


@rubric_item("Taken branches and jumps", points=5, id="branches")
@number("4.4")
@visibility(error=VISIBLE)
def test_branches(score: Score):
    check_report(score, [("li", 1, 1), ("beq", 1, 1, 3), ("li", 2, 2), HALT], report(3, 9, branches=2),
                 "a taken branch adds 2 cycles", points=1.5)
    check_report(score, [("li", 1, 1), ("bne", 1, 1, 3), ("li", 2, 2), HALT], report(4, 8),
                 "a branch that isn't taken adds none", points=1.5)
    check_report(score, [("jmp", 2), ("li", 1, 1), HALT], report(2, 8, branches=2), "jmp adds 2 cycles")
    check_report(score, [("li", 1, 3), ("addi", 1, 1, -1), ("bne", 1, 0, 1), HALT], report(8, 16, branches=4),
                 "a loop that goes round three times")


def report_programs(score: Score, programs, points):
    for c in programs:
        with score.check(points=points / len(programs), reason=f"{c['name']}.asm"):
            problem = report_difference(c["pipeline"], minnow.pipeline(c["code"], c["data"], c["max_steps"]), KEYS)
            assert problem is None, problem


@rubric_item("The sample programs' cycle counts", points=4, id="pipeline-samples")
@number("4.5")
@visibility(error=VISIBLE)
def test_sample_programs(score: Score):
    report_programs(score, cases(visible=True, halting=True), 4)


@rubric_item("More programs' cycle counts", points=4, id="pipeline-hidden")
@number("4.6")
@visibility(feedback=AFTER_END, error=HIDDEN)
def test_hidden_programs(score: Score):
    report_programs(score, cases(visible=False, halting=True), 4)


@rubric_item("Programs that don't halt report their error", points=2, id="pipeline-errors")
@number("4.7")
@visibility(error=VISIBLE)
@timeout(5)
def test_errors(score: Score):
    oops = case("oops")
    with score.check(points=1, reason="oops.asm divides by zero"):
        problem = report_difference(oops["pipeline"], minnow.pipeline(oops["code"], oops["data"]), ("status", "error"))
        assert problem is None, problem
    with score.check(points=1, reason="a program that never halts, with max_steps=50"):
        got = minnow.pipeline(case("runaway")["code"], {}, 50)
        expected = {"status": "error", "error": "step limit of 50 reached"}
        problem = report_difference(expected, got, ("status", "error"))
        assert problem is None, problem
