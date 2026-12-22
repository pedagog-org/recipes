# The largest of seven numbers, some negative.
.data 0: -12, 7, -30, 41, 0, 41, -2
        li   r1, 0          # address
        li   r2, 7          # count
        lw   r3, 0(r1)      # best so far
        addi r1, r1, 1
loop:   lw   r4, 0(r1)
        blt  r4, r3, skip
        addi r3, r4, 0
skip:   addi r1, r1, 1
        blt  r1, r2, loop
        out  r3
        halt
