# The dot product of two vectors of four: lots of independent work around slow multiplies.
.data 0: 3, -1, 4, 2
.data 8: 5, 9, -2, 6
        li   r1, 0          # i
        li   r2, 4          # length
        li   r3, 0          # total
loop:   lw   r4, 0(r1)
        lw   r5, 8(r1)
        mul  r6, r4, r5
        addi r1, r1, 1
        add  r3, r3, r6
        blt  r1, r2, loop
        sw   r3, 16(r0)
        out  r3
        halt
