# Minnow: build a tiny computer

Minnow is a small, made-up computer. In this assignment you'll bring it to life
in Python, one piece at a time:

| Part | You write | Points |
| --- | --- | --- |
| 1 | `assemble()` reads Minnow assembly; `decode()` reads machine code | 20 |
| 2 | `Machine` runs a program one instruction at a time | 30 |
| 3 | `trace()` shows what every instruction did | 20 |
| 4 | `pipeline()` counts the cycles a pipelined Minnow would take | 30 |
| Extra credit | `out_of_order()` counts them for an out-of-order Minnow | +10 |

Each part builds on the one before, but each is graded on its own: the tests
for Part 2 hand your `Machine` ready-made instructions, so a bug in Part 1
doesn't cost you Part 2.

## Your files

| File | What it is |
| --- | --- |
| `minnow.py` | Your work. A few helpers are written for you, at the top and the bottom. |
| `programs/*.asm` | Sample programs, with their expected traces in `programs/*.trace`. |
| `programs/countdown.hex` | `countdown.asm` as machine code, for Part 1's `decode()`. |
| `check.py` | Checks your work against the sample programs. |

Try a program from the terminal (once Parts 1 and 2 work):

```console
$ python3 minnow.py run programs/countdown.asm
status: halted after 18 steps
output: 5 4 3 2 1
registers: r0=0 r1=0 r2=0 r3=0 r4=0 r5=0 r6=0 r7=0
memory: (all zero)
$ python3 minnow.py trace programs/countdown.asm     # Part 3
$ python3 minnow.py cycles programs/countdown.asm    # Part 4 and the extra credit
```

and check everything you've done so far:

```console
$ python3 check.py          # or: python3 check.py 2   for one part
Part 1, assemble and decode: 5/5 programs
Part 2, the machine: 4/5 programs
  divmod.asm: output should end as [9, 2, -9, 2], not [9, 2, -10, -3]
Part 3, the trace: not started
...
```

The graders run more programs than these, so passing `check.py` is a good
sign, not a guarantee. Write a few programs of your own, too.

## The Minnow machine

- **8 registers**, `r0` to `r7`. Every one is an ordinary register (there's no
  special zero register), and they all start at 0.
- **256 words of memory**, addresses 0 to 255, all starting at 0 unless the
  program's `.data` says otherwise.
- **Every value is a 16-bit signed integer**, from -32768 to 32767. A result that
  doesn't fit wraps around, like a car's odometer: `30000 + 30000` is `-5536`.
  `wrap16(x)` in `minnow.py` does this for you.
- **The program** is a list of instructions, numbered from 0. The **pc**
  (program counter) is the number of the next one to run. It starts at 0 and
  usually goes up by 1; branches and jumps set it to something else.
- **Output:** `out` adds a value to the machine's output, a list.

## The instructions

`rd` is the register written; `rs` and `rt` are registers read; `imm` is a
number in the instruction (-32768 to 32767); `label` is a place in the
program. "Reads" and "writes" matter for Part 4.

| Instruction | What it does | Reads | Writes | Opcode |
| --- | --- | --- | --- | --- |
| `halt` | Stop the machine. The pc stays on the `halt`. | | | 0 |
| `li rd, imm` | `rd = imm` (load immediate) | | rd | 1 |
| `add rd, rs, rt` | `rd = rs + rt` | rs, rt | rd | 2 |
| `sub rd, rs, rt` | `rd = rs - rt` | rs, rt | rd | 3 |
| `mul rd, rs, rt` | `rd = rs * rt` | rs, rt | rd | 4 |
| `div rd, rs, rt` | `rd = rs / rt`, rounded toward zero | rs, rt | rd | 5 |
| `and rd, rs, rt` | `rd = rs & rt` (bitwise and) | rs, rt | rd | 6 |
| `or rd, rs, rt` | `rd = rs \| rt` (bitwise or) | rs, rt | rd | 7 |
| `addi rd, rs, imm` | `rd = rs + imm` | rs | rd | 8 |
| `lw rd, imm(rs)` | `rd = mem[rs + imm]` (load word) | rs | rd | 9 |
| `sw rt, imm(rs)` | `mem[rs + imm] = rt` (store word) | rt, rs | | 10 |
| `beq rs, rt, label` | if `rs == rt`, jump to `label` | rs, rt | | 11 |
| `bne rs, rt, label` | if `rs != rt`, jump to `label` | rs, rt | | 12 |
| `blt rs, rt, label` | if `rs < rt`, jump to `label` | rs, rt | | 13 |
| `jmp label` | jump to `label` | | | 14 |
| `out rs` | add `rs`'s value to the output | rs | | 15 |

Two things to watch:

- **`div` rounds toward zero**, as C and Java do: `-7 / 2` is `-3`. Python's `//`
  rounds down (`-7 // 2` is `-4`), so you can't use it as it is.
- **Every result wraps to 16 bits**, including `mul` and `div` (`-32768 / -1`
  is 32768, which wraps to `-32768`). `and` and `or` of two 16-bit values always
  fit.

## Part 1: assemble and decode (20 points)

### Assembly text

```asm
# Count down from 5 and print each number.
        li   r1, 5          # the counter
        li   r2, 0          # stop when the counter reaches this
loop:   out  r1
        addi r1, r1, -1
        bne  r1, r2, loop   # go round again until r1 == 0
        halt
```

- **One instruction per line.** Operands are separated by commas; spaces around
  them don't matter. Mnemonics and register names can be upper or lower case
  (`ADD R1, r2, r3` is fine).
- **Comments** start with `#` and run to the end of the line. Blank lines are
  ignored.
- **Labels** are a name and a colon: letters, digits and `_`, not starting with a
  digit. A label names the next instruction, whether it's on the same line or
  further down; several labels can name the same instruction. A label after the
  last instruction names the instruction number just past the end.
- **Numbers** are decimal (`42`, `-7`) or hexadecimal (`0x1F`).
- **A branch or jump target** is a label or an instruction number (`jmp 0`).
- **`.data addr: v1, v2, ...`** puts values in memory before the program starts,
  at `addr`, `addr + 1`, and so on. It can go anywhere in the file, and isn't an
  instruction.

### `assemble(source)` returns `(code, data)`

`code` is a list of instruction **tuples**: the mnemonic, then the operands as
numbers, with labels replaced by instruction numbers. `data` is a dict
`{address: value}`.

| Assembly | Tuple |
| --- | --- |
| `add r1, r2, r3` | `("add", 1, 2, 3)` |
| `li r1, -7`, `addi r1, r2, 5` | `("li", 1, -7)`, `("addi", 1, 2, 5)` |
| `lw r1, 4(r2)`, `sw r3, -1(r4)` | `("lw", 1, 2, 4)`, `("sw", 3, 4, -1)`: register, base, offset |
| `bne r1, r2, loop` | `("bne", 1, 2, 2)` if `loop` is instruction 2 |
| `jmp 7`, `out r3`, `halt` | `("jmp", 7)`, `("out", 3)`, `("halt",)` |

For the countdown above, `assemble()` returns

```python
([("li", 1, 5), ("li", 2, 0), ("out", 1), ("addi", 1, 1, -1), ("bne", 1, 2, 2), ("halt",)], {})
```

`format_instr()` (written for you) goes the other way: `format_instr(("lw", 1, 2, 4))`
is `"lw r1, 4(r2)"`.

### Mistakes

When the source has a mistake, raise `ValueError` with a message that starts
with `line N:`, the line it's on (counting from 1). What follows is up to you;
make it helpful. Report the first mistake:

| Source | Raise |
| --- | --- |
| `move r2, r1` | `ValueError("line 2: unknown instruction 'move'")` |
| `add r1, r2` | `ValueError("line 1: add takes 3 operands, not 2")` |
| `li r8, 2` | a register that doesn't exist |
| `li r1, 40000` | an immediate that doesn't fit in 16 bits |
| `beq r1, r1, nowhere` | a label that isn't defined (the line that uses it) |
| `a: halt` twice | a label defined twice (the second one) |
| `lw r1, r2` | a memory operand that isn't `offset(register)` |
| `.data 254: 1, 2, 3` | values that don't fit in memory |

### Machine code and `decode(word)`

Each instruction is also one 32-bit word. The fields, from the top bit down:

| Bits | 31–28 | 27–25 | 24–22 | 21–19 | 18–16 | 15–0 |
| --- | --- | --- | --- | --- | --- | --- |
| Field | opcode | A | B | C | always 0 | imm |

| Instructions | A | B | C | imm |
| --- | --- | --- | --- | --- |
| `add sub mul div and or` | rd | rs | rt | |
| `li` | rd | | | imm |
| `addi` | rd | rs | | imm |
| `lw`, `sw` | rd or rt | rs (the base) | | offset |
| `beq bne blt` | rs | rt | | target |
| `jmp` | | | | target |
| `out` | rs | | | |
| `halt` | | | | |

`imm` is 16-bit two's complement: `0xFFFF` is -1, `0x8000` is -32768. Every
field an instruction doesn't use (the blanks above) must be 0; if one isn't,
raise `ValueError`.

**Example:** `0x9940FFFE` is `1001 100 101 000 000 1111111111111110` in binary:
opcode 9 (`lw`), A = 4, B = 5, C = 0, imm = `0xFFFE` = -2. So
`decode(0x9940FFFE)` is `("lw", 4, 5, -2)`, which is `lw r4, -2(r5)`.

`programs/countdown.hex` is a whole program in machine code, one word per line;
`python3 minnow.py run programs/countdown.hex` runs it through your `decode()`.

### Done when

- `python3 check.py 1` passes, and
- `assemble()` raises a `line N:` error for each mistake in the table above.

## Part 2: the machine (30 points)

`Machine(code, data)` is a fresh machine holding a program (a list of tuples,
as `assemble()` returns) and its starting memory. It has these attributes,
which the tests read:

| Attribute | Starts as | Is |
| --- | --- | --- |
| `regs` | `[0] * 8` | the registers |
| `mem` | 256 zeros, then `data` | memory |
| `pc` | `0` | the number of the next instruction to run |
| `steps` | `0` | how many instructions have run |
| `output` | `[]` | what `out` has output |
| `status` | `"running"` | then `"halted"` or `"error"` |
| `error` | `None` | the error's message, once `status` is `"error"` |

- **`step()`** runs the one instruction at `pc`: it changes what the
  instruction says, moves `pc` on, and adds 1 to `steps`. Once the machine has
  stopped (halted or hit an error), `step()` does nothing.
- **`run(max_steps=10_000)`** steps until the machine stops, and returns its
  `status`. If it has already run `max_steps` instructions and is still running,
  it stops with an error instead of running another, so a program that loops
  forever can't hang your machine.

**Example.** This program counts r2 up to r1:

```asm
0:      li   r1, 6
1:      li   r2, 0
2: up:  addi r2, r2, 1
3:      blt  r2, r1, up
4:      out  r2
5:      halt
```

| After | pc | steps | r1 | r2 | status |
| --- | --- | --- | --- | --- | --- |
| `Machine(code, {})` | 0 | 0 | 0 | 0 | running |
| `step()` (li) | 1 | 1 | 6 | 0 | running |
| `step()` (li) | 2 | 2 | 6 | 0 | running |
| `step()` (addi) | 3 | 3 | 6 | 1 | running |
| `step()` (blt: 1 < 6, jump) | 2 | 4 | 6 | 1 | running |
| `run()` | 5 | 16 | 6 | 6 | halted |

### Errors

Some instructions can't run. When one can't, the machine stops: `status`
becomes `"error"` and `error` is the message below, exactly. **The instruction
that failed changes nothing**: no register or memory changes, `pc` stays on it,
and `steps` doesn't count it.

| What happened | `error` |
| --- | --- |
| `div` by zero | `division by zero at pc 4` |
| `lw` or `sw` outside 0–255 | `memory address 300 is out of range at pc 4` |
| `pc` isn't an instruction (ran off the end, or jumped away) | `pc 7 is outside the program` |
| `run()` reached `max_steps` | `step limit of 10000 reached` |

(With the pc, address and limit that actually happened, of course.)

### Done when

- `python3 check.py 2` passes;
- `python3 minnow.py run programs/oops.asm` stops with
  `division by zero at pc 2`; and
- a loop that never ends stops at the step limit.

## Part 3: the trace (20 points)

`trace(code, data=None, max_steps=10_000)` runs a program on a fresh machine and
returns its trace: a list of strings, one per instruction run, saying what it
changed. Each line is the instruction's number, a colon, the instruction (as
`format_instr()` writes it), ` | `, and what it did:

| The instruction | What it did |
| --- | --- |
| wrote a register | `r3=42` |
| stored to memory (`sw`) | `mem[20]=108` |
| a branch that jumped, or `jmp` | `pc=7` |
| a branch that didn't | `not taken` |
| `out` | `out 12` |
| `halt` | `halted` |

If the machine stops with an error, the last line is `error: ` and its message.

**Example:** the first lines of `programs/countdown.trace`, then the end of
`programs/oops.trace`:

```text
0: li r1, 5 | r1=5
1: li r2, 0 | r2=0
2: out r1 | out 5
3: addi r1, r1, -1 | r1=4
4: bne r1, r2, 2 | pc=2
2: out r1 | out 4
...
4: bne r1, r2, 2 | not taken
5: halt | halted
```

```text
4: addi r2, r2, -1 | r2=0
5: jmp 2 | pc=2
error: division by zero at pc 2
```

Lines must match exactly, so a trace is easy to compare with `diff`:

```console
$ python3 minnow.py trace programs/sum.asm | diff - programs/sum.trace
```

No output from `diff` means they match. When they don't, the grader's feedback
shows the first line that differs.

### Done when

`python3 check.py 3` passes, and so does the `diff` above for every sample
program.

## Part 4: the pipeline (30 points)

A real processor doesn't run one instruction from start to finish before
starting the next. It works like a laundry: while one load dries, the next is
washing. Pipelined Minnow has five **stages**, and each instruction spends at
least one cycle in each:

| Stage | Does |
| --- | --- |
| **F**etch | reads the instruction |
| **D**ecode | works out what it is and reads its registers |
| e**X**ecute | does the arithmetic, works out an address, or decides a branch |
| **M**emory | `lw` and `sw` use memory here |
| **W**rite back | the result goes into its register |

With no delays, one instruction finishes every cycle. The first one takes 5
cycles to get through, so a program that runs **n** instructions (counting the
`halt`) takes **n + 4** cycles. Results are **forwarded**: an instruction can use
the result of the one just before it without waiting for its Write back.

Three things add **bubbles**, cycles where nothing finishes:

| Bubbles | When |
| --- | --- |
| **load_use**: 1 | an instruction reads a register that the instruction just before it loaded with `lw` (the value only arrives after Memory) |
| **mul_div**: 2 | every `mul` and `div`: they spend 3 cycles in Execute, and everything behind them waits |
| **branches**: 2 | every branch that jumps, and every `jmp`: Minnow fetches the next two instructions in order before Execute decides, and throws them away |

"Reads" means the Reads column of the instruction table: `sw r2, 0(r1)` reads
both r2 and r1. An instruction that only *writes* the loaded register
doesn't wait.

**cycles = n + 4 + load_use + mul_div + branches**

**Example:**

```asm
0:       li   r1, 10
1:       lw   r2, 0(r1)
2:       add  r3, r2, r2        # reads r2 straight after lw loaded it: 1 bubble
3:       mul  r4, r3, r3        # 2 bubbles
4:       beq  r4, r4, done      # jumps: 2 bubbles
5:       out  r4
6:       out  r3
7: done: halt
```

It runs 6 instructions (0–4 and 7), so it takes 6 + 4 + 1 + 2 + 2 = **15** cycles.
Cycle by cycle (`-` is waiting, `x` is thrown away):

```text
cycle               1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
0 li   r1, 10       F  D  X  M  W
1 lw   r2, 0(r1)       F  D  X  M  W
2 add  r3, r2, r2         F  D  -  X  M  W
3 mul  r4, r3, r3            F  -  D  X  X  X  M  W
4 beq  r4, r4, 7                   F  D  -  -  X  M  W
5 out  r4                             F  -  -  D  x
6 out  r3                                      F  x
7 halt                                            F  D  X  M  W
```

`pipeline(code, data=None, max_steps=10_000)` runs the program and returns a dict:

```python
{"status": "halted", "instructions": 6, "cycles": 15, "load_use": 1, "mul_div": 2, "branches": 2}
```

`load_use`, `mul_div` and `branches` count bubble *cycles*, not instructions.
If the program doesn't halt, return `{"status": "error", "error": <the machine's error>}`.

Hint: you need the instructions in the order they actually ran, and which
branches jumped. Your `Machine` already knows both.

### Done when

`python3 check.py 4` passes, and `python3 minnow.py cycles programs/sum.asm`
says 50 cycles.

## Extra credit: out of order (up to 10 bonus points)

*Optional.* Bonus points add to your score; skipping this costs nothing.

In the example above, everything behind the `mul` waits for it, even
instructions that don't need its result. An **out-of-order** processor lets
them go ahead. It still fetches in order and still writes back in order (so
the program's results don't change), but in between it starts each
instruction as soon as its operands are ready.

Out-of-order Minnow works out a **start** cycle (its first cycle in Execute)
and a **write-back** cycle for each instruction it runs, in the order they
run. For instruction *i*:

1. **Fetch** stays in order, one instruction per cycle. Instruction 0 can
   start in cycle 3 at the earliest, and each later one a cycle after the
   one before it could. After a branch that jumps (or a `jmp`), fetching
   restarts: the next instruction can't start before that branch's start + 3,
   and the ones after it follow a cycle apart.
2. **Operands:** *i* can't start until every register it reads is ready. A
   result is ready at its instruction's start + 1, or + 2 for `lw`, or + 3 for
   `mul` and `div`.
3. **One multiply/divide unit:** a `mul` or `div` can't start until 3 cycles
   after the previous `mul` or `div` started.
4. **Memory stays in order:** a `lw` or `sw` can't start before the previous
   `lw` or `sw` started + 1.
5. **A reorder buffer of 8:** *i* can't start until instruction *i* − 8 has
   written back (write-back + 1).
6. *i* starts at the **earliest cycle** that all of these allow.
7. **Write back** is in order: at start + 2 (start + 4 for `mul` and `div`), or
   in the same cycle as the instruction before it, whichever is later. Several
   instructions can write back in one cycle.

The program takes as many cycles as its last instruction's write-back. (The
in-order pipeline is the same, plus one rule: each instruction starts at
least one cycle after the one before it, or three after a `mul` or `div`.
That's where Part 4's bubbles come from.)

**Example:**

| # | Instruction | In order: start | Out of order: start | Why | Write back |
| --- | --- | --- | --- | --- | --- |
| 0 | `li r1, 3` | 3 | 3 | | 5 |
| 1 | `li r2, 4` | 4 | 4 | | 6 |
| 2 | `mul r3, r1, r2` | 5 | 5 | | 9 |
| 3 | `add r4, r3, r1` | 8 | 8 | waits for r3 (5 + 3) | 10 |
| 4 | `li r5, 1` | 9 | **7** | needs nothing; fetch allows cycle 7 | 10 (in order) |
| 5 | `addi r6, r5, 2` | 10 | **8** | r5 ready at 7 + 1 | 10 |
| 6 | `out r4` | 11 | **9** | r4 ready at 8 + 1 | 11 |
| 7 | `halt` | 12 | **10** | | 12 |

In order this takes 14 cycles; out of order, **12**, so it saves 2.

`out_of_order(code, data=None, max_steps=10_000)` returns

```python
{"status": "halted", "cycles": 12, "saved": 2, "start": [3, 4, 5, 8, 7, 8, 9, 10]}
```

where `saved` is `pipeline()`'s cycles minus these, and `start` lists each
instruction's start cycle in the order they ran. If the program doesn't halt,
return the same error dict as `pipeline()`.

### Done when

`python3 check.py ec` passes. Which sample programs gain the most, and why do
`countdown.asm` and `fib.asm` gain nothing?

## How you're graded

- The tests import your `minnow.py` and call the functions and attributes
  described here, so keep their names and arguments as they are. You can add
  anything else you like.
- Each part has tests on small examples, on the sample programs, and on hidden
  programs you haven't seen. Most tests give partial credit, one check at a
  time.
- You see your score on every test straight away. On the small examples and
  the sample programs you also see the feedback (what was checked, and the
  first thing that differs) and any error your code raised. For hidden
  programs, the feedback appears after the deadline.
- Each test runs your code in a fresh process with a time limit (5 to 20
  seconds; these programs need a fraction of that). A program that loops
  forever has to be stopped by your step limit, or the test runs out of time.
- Don't print from `trace()` or `pipeline()`: return the value.

## Tips

- Get one instruction working end to end before writing the others.
- Have `step()` return a short description of what it changed (`"r3=42"`);
  `trace()` is then nearly done.
- Write your own small programs in `programs/`. The CLI runs any `.asm` file.
- When a trace differs, find the first line that's wrong. Every line after it
  is usually wrong because of it.
