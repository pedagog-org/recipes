# Collatz from 7: print each value until it reaches 1, then the step count.
        li   r1, 7
        li   r2, 2
        li   r3, 3
        li   r4, 1
        li   r7, 0          # steps
loop:   out  r1
        beq  r1, r4, done
        div  r5, r1, r2
        mul  r6, r5, r2
        beq  r6, r1, even
        mul  r1, r1, r3     # odd: 3n + 1
        addi r1, r1, 1
        jmp  count
even:   addi r1, r5, 0      # even: n / 2
count:  addi r7, r7, 1
        jmp  loop
done:   out  r7
        halt
