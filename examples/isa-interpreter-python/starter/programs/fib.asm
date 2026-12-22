# Store the first eight Fibonacci numbers at addresses 0 to 7, printing each.
        li   r1, 0          # fib(i)
        li   r2, 1          # fib(i + 1)
        li   r3, 0          # i, also the address to store at
        li   r4, 8          # how many to make
next:   sw   r1, 0(r3)
        out  r1
        add  r5, r1, r2     # fib(i + 2)
        addi r1, r2, 0      # slide the window along
        addi r2, r5, 0
        addi r3, r3, 1
        blt  r3, r4, next
        halt
