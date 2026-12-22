"""Extra credit: out_of_order(), cycles on the out-of-order core. Bonus points only."""

from pedagog_pytest import AFTER_END, HIDDEN, VISIBLE, ExtraCredit, Score, number, rubric_item, visibility

import minnow
from _golden import cases

HALT = ("halt",)


def ooo_difference(expected, got, names):
    """How an out_of_order() report differs, naming the first instruction that starts at the wrong time."""
    got = dict(got)
    for key in ("status", "cycles", "saved"):
        if got.get(key) != expected[key]:
            return f"{key} should be {expected[key]!r}, not {got.get(key)!r}"
    start = list(got.get("start") or [])
    for i, (e, g) in enumerate(zip(expected["start"], start)):
        if e != g:
            return f"instruction {i} run ({names[i]}) should start in cycle {e}, not {g}"
    if len(start) != len(expected["start"]):
        return f"start should list {len(expected['start'])} cycles, one per instruction run, not {len(start)}"
    return None


def check_ooo(score, code, cycles, saved, start, reason, data=None):
    with score.check(points=1, reason=reason):
        names = [str(code[pc]) for pc in range(len(code))]  # these snippets run straight through
        expected = {"status": "halted", "cycles": cycles, "saved": saved, "start": start}
        problem = ooo_difference(expected, minnow.out_of_order(code, data or {}), names)
        assert problem is None, problem


@rubric_item("Extra credit: what the out-of-order core overlaps", points=4, id="ooo-rules",
             extra_credit=ExtraCredit.BONUS)
@number("5.1")
@visibility(error=VISIBLE)
def test_rules(score: Score):
    check_ooo(score, [("li", 1, 3), ("li", 2, 4), ("mul", 3, 1, 2), ("li", 4, 1), ("li", 5, 2), ("add", 6, 4, 5), HALT],
              11, 2, [3, 4, 5, 6, 7, 8, 9], "independent instructions run while a mul works")
    check_ooo(score, [("li", 1, 2), ("mul", 2, 1, 1), ("mul", 3, 1, 1), ("li", 4, 7), HALT],
              11, 2, [3, 4, 7, 6, 7], "there's one multiply/divide unit, busy for 3 cycles")
    check_ooo(score, [("li", 1, 2), ("div", 2, 1, 1), ("lw", 3, 2, 0), ("lw", 4, 0, 5), ("add", 5, 4, 4), HALT],
              12, 1, [3, 4, 7, 8, 10, 8], "loads and stores start in program order")
    check_ooo(score, [("li", 1, 2), ("mul", 2, 1, 1), ("mul", 3, 2, 2), ("mul", 4, 3, 3)]
              + [("li", 5, i) for i in range(10)] + [HALT],
              19, 6, [3, 4, 7, 10, 7, 8, 9, 10, 11, 12, 13, 15, 15, 16, 17],
              "the reorder buffer holds 8 instructions")


def ooo_programs(score: Score, programs, points):
    for c in programs:
        with score.check(points=points / len(programs), reason=f"{c['name']}.asm"):
            names = [line.split(" | ")[0] for line in c["trace"]]
            got = minnow.out_of_order(c["code"], c["data"], c["max_steps"])
            problem = ooo_difference(c["out_of_order"], got, names)
            assert problem is None, problem


@rubric_item("Extra credit: the sample programs out of order", points=3, id="ooo-samples",
             extra_credit=ExtraCredit.BONUS)
@number("5.2")
@visibility(error=VISIBLE)
def test_sample_programs(score: Score):
    ooo_programs(score, cases(visible=True, halting=True), 3)


@rubric_item("Extra credit: more programs out of order", points=3, id="ooo-hidden",
             extra_credit=ExtraCredit.BONUS)
@number("5.3")
@visibility(feedback=AFTER_END, error=HIDDEN)
def test_hidden_programs(score: Score):
    ooo_programs(score, cases(visible=False, halting=True), 3)
