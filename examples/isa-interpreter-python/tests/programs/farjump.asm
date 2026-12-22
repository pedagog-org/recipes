# Jumps to a label after the last instruction.
        li   r1, 1
        li   r2, 1
        beq  r1, r2, end
        halt
end:
