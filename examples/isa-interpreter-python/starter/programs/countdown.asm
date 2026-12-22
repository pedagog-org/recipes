# Count down from 5 and print each number.
        li   r1, 5          # the counter
        li   r2, 0          # stop when the counter reaches this
loop:   out  r1
        addi r1, r1, -1
        bne  r1, r2, loop   # go round again until r1 == 0
        halt
