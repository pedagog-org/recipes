# Add up the six numbers stored at addresses 10 to 15, print the total
# and store it at address 20.
.data 10: 4, 8, 15, 16, 23, 42

        li   r1, 10         # address of the next number
        li   r2, 16         # one past the last address
        li   r3, 0          # running total
loop:   lw   r4, 0(r1)
        add  r3, r3, r4
        addi r1, r1, 1
        blt  r1, r2, loop
        sw   r3, 4(r2)      # address 16 + 4 = 20
        out  r3
        halt
