# Never halts: counts up by 2 from 10 looking for 5, which is odd.
        li   r1, 10
        li   r2, 5
loop:   addi r1, r1, 2
        bne  r1, r2, loop
        halt
