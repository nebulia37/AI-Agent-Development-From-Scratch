#!/usr/bin/env python3
"""fib.py 的单元测试（F(0)=0 约定）：python3 fib_test.py（无需 pytest）"""
import subprocess
import sys

from fib import fib


def run(n):
    """返回 (stdout, 退出码)"""
    p = subprocess.run([sys.executable, "fib.py", str(n)],
                       capture_output=True, text=True)
    return p.stdout.strip(), p.returncode


def main():
    # 1. 数列（F(0)=0, F(1)=1, ...）
    expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]
    assert [fib(n) for n in range(0, 13)] == expected, "前 13 项不符"
    print("✔ 前 13 项:", expected)

    # 2. 题目要求：n=10 应输出 55（两种约定在此一致）
    out, code = run(10)
    assert (out, code) == ("55", 0), f"n=10 失败: {out!r}, exit={code}"
    print("✔ CLI n=10 -> 55, exit=0")

    # 3. 边界 n=0
    out, code = run(0)
    assert (out, code) == ("0", 0), f"n=0 失败: {out!r}, exit={code}"
    print("✔ CLI n=0 -> 0, exit=0")

    # 4. 已知大数
    assert fib(30) == 832040 and fib(90) == 2880067194370816120
    print("✔ F(30)=832040, F(90)=2880067194370816120")

    # 5. 递推关系
    assert all(fib(n) == fib(n - 1) + fib(n - 2) for n in range(2, 50))
    print("✔ 递推关系成立 (2<=n<50)")

    # 6. 错误处理
    assert run(-5)[1] == 1, "n=-5 应退出码 1"
    assert run(-1)[1] == 1, "n=-1 应退出码 1"
    p = subprocess.run([sys.executable, "fib.py"], capture_output=True, text=True)
    assert p.returncode == 2, "缺参数应退出码 2"
    p = subprocess.run([sys.executable, "fib.py", "abc"], capture_output=True, text=True)
    assert p.returncode == 2, "非整数应退出码 2"
    print("✔ 错误处理: -5/-1 -> 1, 缺参数/'abc' -> 2")

    print("\n全部测试通过 ✅")


if __name__ == "__main__":
    main()
