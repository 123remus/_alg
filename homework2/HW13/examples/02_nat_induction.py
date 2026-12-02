#!/usr/bin/env python3
"""HW13 範例 2：自然數與數學歸納法。

Lean 裡的自然數不是內建的黑盒子，而是用皮亞諾公理建出來的：
  0 : Nat
  succ : Nat → Nat
  Nat.rec / induction：數學歸納法

lean4py 的 Nat 只是把 Python int 包一層，所以「加法」直接算；
NatInduction.prove(P, n) 會真的檢查 P(0), P(1), ..., P(n)。
這不是對「所有 n」的符號證明，而是有限範圍的驗證。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lean4py.nat import (
    Nat, nat, succ, pred,
    nat_add, nat_mul, nat_sub, NatInduction,
)


def section(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def numeral(n):
    """用 zero / succ 一步一步做出自然數 n。"""
    result = nat(0)
    for _ in range(n):
        result = succ(result)
    return result


def demo_peano():
    section("1. 用 zero 與 succ 造出自然數")
    print("nat(0)          =", nat(0))
    for n in range(6):
        chain = "succ(" * n + "zero()" + ")" * n if n else "zero()"
        print(f"{n} = {chain:<28} = {numeral(n)}")
    print()
    print("pred(succ(n)) = n：", pred(succ(numeral(7))))
    print("注意：lean4py 的 Nat 底層是 Python int，所以只能看到結果，")
    print("      看不到 Lean 那種 succ(succ(zero)) 的原始建構子。")


def demo_arithmetic():
    section("2. 加法與乘法")
    a, b = numeral(3), numeral(4)
    print(f"{a} + {b} = {nat_add(a, b)}")
    print(f"{a} * {b} = {nat_mul(a, b)}")
    print(f"{a} - {numeral(5)} = {nat_sub(a, numeral(5))}  (自然數減法會截斷在 0)")
    print()
    print("加法表（0..5）：")
    print("      " + "".join(f"{j:>6}" for j in range(6)))
    for i in range(6):
        row = "".join(f"{nat_add(numeral(i), numeral(j)).n:>6}" for j in range(6))
        print(f"{i:>4}  {row}")


def induction_table(predicates, up_to=8):
    header = f"{'n':>3}  " + "  ".join(f"{name:<18}" for name, _ in predicates)
    print(header)
    print("-" * len(header))
    for n in range(up_to + 1):
        row = f"{n:>3}  "
        for _, predicate in predicates:
            row += f"{str(NatInduction.prove(predicate, numeral(n))):<20}"
        print(row)


def demo_induction():
    section("3. NatInduction.prove：有限範圍的歸納驗證")

    predicates = [
        ("0 + n = n", lambda k: nat_add(nat(0), k) == k),
        ("n + 0 = n", lambda k: nat_add(k, nat(0)) == k),
        ("n * 1 = n", lambda k: nat_mul(k, nat(1)) == k),
        ("n + n = 2 * n", lambda k: nat_add(k, k) == nat_mul(nat(2), k)),
        ("n + 0 = n + 1", lambda k: nat_add(k, nat(0)) == nat_add(k, nat(1))),
    ]

    print("每一格是 NatInduction.prove(P, n) 的結果：")
    print("True 代表 P(0)、P(1)、...、P(n) 全部成立。")
    print("最後一列是刻意寫錯的命題，用來確認檢查器真的會說 False。")
    print()
    induction_table(predicates, up_to=8)


def demo_real_lean():
    section("4. 對照真正的 Lean 4：induction tactic")
    print("下面這段是真正的 Lean 4 語法（本作業沒有執行它）：")
    print()
    print("  theorem zero_add (n : Nat) : 0 + n = n := by")
    print("    induction n with")
    print("    | zero => rfl")
    print("    | succ n ih => simp [Nat.add_succ, ih]")
    print()
    print("差異：Lean 的 induction 會產生「任意 n」的符號目標，")
    print("      base case 證 P(0)，step case 用 ih : P(n) 證 P(n+1)。")
    print("      lean4py 只能對 concrete 的 0..n 逐一檢查。")


def main():
    print("HW13 / 範例 2：自然數與歸納法")
    demo_peano()
    demo_arithmetic()
    demo_induction()
    demo_real_lean()
    print()
    print("完成：有限枚舉可以抓錯，但不能取代真正的 ∀n 歸納證明。")


if __name__ == "__main__":
    main()
