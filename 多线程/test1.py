import sys


def fib(n):
    a, b = 0, 1
    while a < n:
        print(a, end=' ')
        a, b = b, a + b
    print()


sys.set_int_max_str_digits(0)
fib(9 ** 9999)
