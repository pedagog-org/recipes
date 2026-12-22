# A bug: the loop divides by r2 after it has counted down to zero.
        li   r1, 60
        li   r2, 3
loop:   div  r3, r1, r2
        out  r3
        addi r2, r2, -1
        jmp  loop
