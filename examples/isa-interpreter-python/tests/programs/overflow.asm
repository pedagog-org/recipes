# Results that don't fit in 16 bits wrap around.
        li   r1, 30000
        add  r2, r1, r1     # 60000 wraps to -5536
        li   r3, -32768
        addi r4, r3, -1     # wraps to 32767
        li   r5, 300
        mul  r6, r5, r5     # 90000 wraps to 24464
        li   r7, -1
        div  r1, r3, r7     # 32768 wraps to -32768
        sub  r5, r3, r4     # -65535 wraps to 1
        out  r2
        out  r4
        out  r6
        out  r1
        out  r5
        halt
