# Fills memory backwards from 250 by 3s until it stores below address 0.
        li   r1, 250
        li   r2, 7
loop:   sw   r2, 0(r1)
        addi r1, r1, -3
        jmp  loop
