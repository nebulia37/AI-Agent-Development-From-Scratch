#!/usr/bin/env python3
"""输出第 n 个斐波那契数（F(1)=1, F(2)=1）。"""

import sys


def fib(n: int) -> int:
    if n < 1:
        raise ValueError("n 必须为正整数")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def main() -> int:
    if len(sys.argv) != 2:
        print(f"用法: {sys.argv[0]} n", file=sys.stderr)
        return 1
    try:
        n = int(sys.argv[1])
    except ValueError:
        print(f"错误: '{sys.argv[1]}' 不是有效的整数", file=sys.stderr)
        return 1
    try:
        print(fib(n))
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
