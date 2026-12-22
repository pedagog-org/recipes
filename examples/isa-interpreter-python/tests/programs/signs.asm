# Division rounds toward zero; and/or work on 16-bit two's complement.
        li   r1, -7
        li   r2, 2
        div  r3, r1, r2     # -3, not -4
        out  r3
        li   r4, -2
        li   r5, 7
        div  r3, r5, r4     # -3
        out  r3
        div  r3, r1, r4     # 3
        out  r3
        li   r6, 0x0F0F
        and  r7, r1, r6     # -7 is 0xFFF9 -> 0x0F09
        out  r7
        or   r7, r1, r6     # 0xFFFF = -1
        out  r7
        halt
