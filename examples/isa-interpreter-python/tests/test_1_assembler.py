"""Part 1: assemble() and decode()."""

import pytest
from pedagog_pytest import AFTER_END, HIDDEN, VISIBLE, Score, number, rubric_item, visibility

import minnow
from _golden import cases


def asm(source):
    code, data = minnow.assemble(source)
    return [tuple(i) for i in code], dict(data)


def check_assembles(score, source, code, data=None, reason="", points=1):
    with score.check(points=points, reason=reason):
        got_code, got_data = asm(source)
        for i, (want, got) in enumerate(zip(code, got_code)):
            assert got == want, f"instruction {i} should be {want}, not {got}"
        assert len(got_code) == len(code), f"there should be {len(code)} instructions, not {len(got_code)}"
        assert got_data == (data or {}), f"the data should be {data or {}}, not {got_data}"


@rubric_item("assemble() reads every kind of instruction", points=5, id="instructions")
@number("1.1")
@visibility(error=VISIBLE)
def test_instructions(score: Score):
    check_assembles(
        score,
        "add r1, r2, r3\nsub r4, r5, r6\nmul r7, r0, r1\ndiv r2, r3, r4\nand r5, r6, r7\nor r0, r1, r2\n",
        [("add", 1, 2, 3), ("sub", 4, 5, 6), ("mul", 7, 0, 1), ("div", 2, 3, 4), ("and", 5, 6, 7), ("or", 0, 1, 2)],
        reason="three-register instructions",
    )
    check_assembles(
        score,
        "li r1, 42\nli r2, -7\nli r3, 0x1F\naddi r4, r1, -32768\naddi r5, r5, 32767\n",
        [("li", 1, 42), ("li", 2, -7), ("li", 3, 31), ("addi", 4, 1, -32768), ("addi", 5, 5, 32767)],
        reason="li and addi, with negative and hex immediates",
    )
    check_assembles(
        score,
        "lw r1, 4(r2)\nsw r3, -1(r4)\nlw r5, 0(r0)\n",
        [("lw", 1, 2, 4), ("sw", 3, 4, -1), ("lw", 5, 0, 0)],
        reason="lw and sw: (register, base, offset)",
    )
    check_assembles(score, "out r6\nhalt\n", [("out", 6), ("halt",)], reason="out and halt", points=0.5)
    check_assembles(
        score,
        "start: beq r1, r2, end\nbne r3, r4, start\nblt r5, r6, end\njmp start\nend: halt\n",
        [("beq", 1, 2, 4), ("bne", 3, 4, 0), ("blt", 5, 6, 4), ("jmp", 0), ("halt",)],
        reason="branches and jmp: labels become instruction numbers",
        points=1.5,
    )


@rubric_item("assemble() handles comments, labels and .data", points=4, id="layout")
@number("1.2")
@visibility(error=VISIBLE)
def test_layout(score: Score):
    check_assembles(
        score,
        "# a comment line\n\n   li r1, 1   # a comment after an instruction\n\n\thalt\n",
        [("li", 1, 1), ("halt",)],
        reason="comments, blank lines and indentation",
    )
    check_assembles(
        score,
        "      li r1, 3\nloop:\nagain: addi r1, r1, -1\n      bne r1, r0, loop\n      jmp again\n      jmp 0\n",
        [("li", 1, 3), ("addi", 1, 1, -1), ("bne", 1, 0, 1), ("jmp", 1), ("jmp", 0)],
        reason="a label on a line of its own, two labels on one instruction, and a number as a target",
    )
    check_assembles(
        score,
        "LI R1, 5\nADD r2,r1,  R1\nSw r2,3(r1)\nHALT\n",
        [("li", 1, 5), ("add", 2, 1, 1), ("sw", 2, 1, 3), ("halt",)],
        reason="upper-case mnemonics and registers, and spacing around commas",
    )
    check_assembles(
        score,
        ".data 10: 4, -8, 0x10\nhalt\n.data 255: 7\n",
        [("halt",)],
        {10: 4, 11: -8, 12: 16, 255: 7},
        reason=".data puts values in memory, anywhere in the file",
    )


MISTAKES = [
    ("li r1, 1\nmove r2, r1\nhalt", 2, "an unknown instruction"),
    ("add r1, r2\n", 1, "too few operands"),
    ("halt r1\n", 1, "an operand halt doesn't take"),
    ("li r1, 1\n\nli r8, 2", 3, "a register that doesn't exist (r8)"),
    ("li r1, 40000", 1, "an immediate that doesn't fit in 16 bits"),
    ("addi r1, r1, ten", 1, "an immediate that isn't a number"),
    ("li r1, 1\n# no label below\nbeq r1, r1, missing", 3, "a label that isn't defined"),
    ("a: halt\na: halt", 2, "a label defined twice"),
    ("li r2, 0\nlw r1, r2", 2, "a memory operand without an offset"),
    ("halt\n.data 254: 1, 2, 3", 2, ".data past the end of memory"),
]


@rubric_item("assemble() reports mistakes with their line number", points=4, id="mistakes")
@number("1.3")
@visibility(error=VISIBLE)
def test_mistakes(score: Score):
    for source, line, what in MISTAKES:
        with score.check(points=4 / len(MISTAKES), reason=what):
            with pytest.raises(ValueError) as raised:
                minnow.assemble(source)
            message = str(raised.value)
            assert message.startswith(f"line {line}:"), f"the ValueError should start with 'line {line}:', not {message!r}"


def assemble_programs(score: Score, programs, points):
    for c in programs:
        with score.check(points=points / len(programs), reason=f"{c['name']}.asm"):
            got_code, got_data = asm(c["source"])
            for i, (want, got) in enumerate(zip(c["code"], got_code)):
                assert got == want, f"instruction {i} should be {want}, not {got}"
            assert len(got_code) == len(c["code"]), f"there should be {len(c['code'])} instructions, not {len(got_code)}"
            assert got_data == c["data"], f"the data should be {c['data']}, not {got_data}"


@rubric_item("The sample programs assemble", points=1, id="assemble-samples")
@number("1.4")
@visibility(error=VISIBLE)
def test_sample_programs(score: Score):
    assemble_programs(score, cases(visible=True), 1)


@rubric_item("More programs assemble", points=2, id="assemble-hidden")
@number("1.5")
@visibility(feedback=AFTER_END, error=HIDDEN)
def test_hidden_programs(score: Score):
    assemble_programs(score, cases(visible=False), 2)


ONE_OF_EACH = [
    (0x12000005, ("li", 1, 5)), (0x22980000, ("add", 1, 2, 3)), (0x39700000, ("sub", 4, 5, 6)),
    (0x4E080000, ("mul", 7, 0, 1)), (0x54E00000, ("div", 2, 3, 4)), (0x6BB80000, ("and", 5, 6, 7)),
    (0x70500000, ("or", 0, 1, 2)), (0x87000064, ("addi", 3, 4, 100)), (0x92800004, ("lw", 1, 2, 4)),
    (0xA7000008, ("sw", 3, 4, 8)), (0xB2800009, ("beq", 1, 2, 9)), (0xC7000000, ("bne", 3, 4, 0)),
    (0xDB80000C, ("blt", 5, 6, 12)), (0xE0000007, ("jmp", 7)), (0xFC000000, ("out", 6)), (0x00000000, ("halt",)),
]
NEGATIVE = [
    (0x1400FFFF, ("li", 2, -1)), (0x8240FFFD, ("addi", 1, 1, -3)),
    (0x9940FFFE, ("lw", 4, 5, -2)), (0x1E008000, ("li", 7, -32768)),
]
NOT_ZERO = [
    (0x22980001, "add with an immediate"),
    (0x12400005, "li with a second register"),
    (0x00010000, "halt with the spare bits set"),
    (0xFC00000A, "out with an immediate"),
]


@rubric_item("decode() turns machine words into instructions", points=4, id="decode")
@number("1.6")
@visibility(error=VISIBLE)
def test_decode(score: Score):
    for word, want in ONE_OF_EACH:
        with score.check(points=1.5 / len(ONE_OF_EACH), reason=f"{word:#010x}: {want[0]}"):
            got = tuple(minnow.decode(word))
            assert got == want, f"decode({word:#010x}) should be {want}, not {got}"
    for word, want in NEGATIVE:
        with score.check(points=1 / len(NEGATIVE), reason=f"{word:#010x}: a negative immediate"):
            got = tuple(minnow.decode(word))
            assert got == want, f"decode({word:#010x}) should be {want}, not {got}"
    for word, what in NOT_ZERO:
        with score.check(points=1 / len(NOT_ZERO), reason=f"{word:#010x}: {what}"):
            with pytest.raises(ValueError):
                minnow.decode(word)
    with score.check(points=0.5, reason="every instruction of the sample programs"):
        for c in cases(visible=True):
            for word, want in zip(c["words"], c["code"]):
                got = tuple(minnow.decode(word))
                assert got == want, f"decode({word:#010x}) should be {want}, not {got}"
