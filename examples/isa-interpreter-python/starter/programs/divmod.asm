# Divide 47 by 5 and by -5: print each quotient and remainder.
# Minnow's div rounds toward zero, so the remainder keeps the sign of 47.
        li   r1, 47
        li   r2, 5
        div  r3, r1, r2     # 9
        mul  r4, r3, r2     # 45
        sub  r5, r1, r4     # remainder 2
        out  r3
        out  r5
        li   r2, -5
        div  r3, r1, r2     # -9
        mul  r4, r3, r2     # 45
        sub  r5, r1, r4     # remainder 2
        out  r3
        out  r5
        halt
