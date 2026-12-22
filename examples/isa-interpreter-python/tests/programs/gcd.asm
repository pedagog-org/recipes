# Euclid's algorithm on 1071 and 462, with the remainder from div and mul.
        li   r1, 1071
        li   r2, 462
        li   r0, 0
loop:   beq  r2, r0, done
        div  r3, r1, r2
        mul  r4, r3, r2
        sub  r5, r1, r4     # r1 mod r2
        addi r1, r2, 0
        addi r2, r5, 0
        jmp  loop
done:   out  r1
        halt
