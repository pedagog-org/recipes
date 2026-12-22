# Bubble sort the five numbers at addresses 100 to 104, in place.
.data 100: 31, -4, 17, 0, 9
        li   r6, 100
        li   r7, 104        # last address
outer:  li   r5, 0          # swapped?
        addi r1, r6, 0
inner:  lw   r2, 0(r1)
        lw   r3, 1(r1)
        blt  r2, r3, noswap
        beq  r2, r3, noswap
        sw   r3, 0(r1)
        sw   r2, 1(r1)
        li   r5, 1
noswap: addi r1, r1, 1
        blt  r1, r7, inner
        li   r4, 0
        bne  r5, r4, outer
        lw   r1, 100(r4)
        out  r1
        lw   r1, 104(r4)
        out  r1
        halt
