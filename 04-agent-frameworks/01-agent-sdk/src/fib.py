#!/usr/bin/env python3
"""输出第 n 个斐波那契数。

约定：F(0) = 0, F(1) = 1, F(n) = F(n-1) + F(n-2)

用法:
    python fib.py <n>

参数校验:
    - 参数个数不对        -> 打印用法，退出码 2
    - 参数不是整数        -> 打印错误，退出码 2
    - n 为负数            -> 输出「不支持」，退出码 1
"""

import sys


def fib(n: int) -> int:
    """返回第 n 个斐波那契数（迭代实现，O(n) 时间 / O(1) 空间）。"""
    if n < 0:
        raise ValueError("n 必须是非负整数")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def main(argv) -> int:
    # 校验 1：参数个数
    if len(argv) != 2:
        print(f"用法: {argv[0]} <n>", file=sys.stderr)
        return 2

    # 校验 2：必须是整数
    try:
        n = int(argv[1])
    except ValueError:
        print(f"错误: 参数 '{argv[1]}' 不是合法的整数", file=sys.stderr)
        return 2

    # 校验 3：不支持负数
    if n < 0:
        print("不支持", file=sys.stderr)
        return 1

    print(fib(n))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
