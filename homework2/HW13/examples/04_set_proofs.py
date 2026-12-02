#!/usr/bin/env python3
"""HW13 範例 4：集合與函數的迷你數學世界。

Lean 的 Set α 本質上是 α → Prop：
  Set α := α → Prop
  x ∈ S 就是 S x
因此「集合證明」最後都會化約成命題邏輯。
lean4py 用 Python 的 set 模擬，適合檢查有限集合的恆等式。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lean4py.sets import (
    Set, Set_from, empty_set,
    in_, subset, union, intersection, difference,
    cartesian, power_set,
)


def section(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def check(name, proposition):
    mark = "OK" if proposition else "FAIL"
    print(f"[{mark}] {name}")


def demo_basic():
    section("1. 基本集合運算")
    A = Set_from([1, 2, 3])
    B = Set_from([2, 3, 4])
    C = Set_from([3, 4, 5])

    print(f"A       = {A}")
    print(f"B       = {B}")
    print(f"C       = {C}")
    print(f"A ∪ B   = {union(A, B)}")
    print(f"A ∩ B   = {intersection(A, B)}")
    print(f"A \\ B   = {difference(A, B)}")
    print(f"∅       = {empty_set()}")
    print(f"1 ∈ A   = {in_(1, A)}")
    print(f"9 ∈ A   = {in_(9, A)}")


def demo_laws():
    section("2. 集合律：用有限集合窮舉驗證")
    A = Set_from([1, 2, 3])
    B = Set_from([2, 3, 4])
    C = Set_from([3, 4, 5])

    check("A ∪ B = B ∪ A（交換律）", union(A, B) == union(B, A))
    check("A ∩ B = B ∩ A（交換律）", intersection(A, B) == intersection(B, A))
    check(
        "(A ∪ B) ∪ C = A ∪ (B ∪ C)（結合律）",
        union(union(A, B), C) == union(A, union(B, C)),
    )
    check(
        "A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)（分配律）",
        intersection(A, union(B, C))
        == union(intersection(A, B), intersection(A, C)),
    )
    check(
        "A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C)（分配律）",
        union(A, intersection(B, C))
        == intersection(union(A, B), union(A, C)),
    )
    check("A ∪ A = A（冪等律）", union(A, A) == A)
    check("A ∩ A = A（冪等律）", intersection(A, A) == A)


def demo_subset():
    section("3. 子集關係")
    A = Set_from([1, 2])
    B = Set_from([1, 2, 3])
    C = Set_from([1, 2, 3])
    D = Set_from([1, 4])

    check("A ⊆ B", subset(A, B))
    check("B ⊆ A", subset(B, A))
    check("B = C 且 B ⊆ C", B == C and subset(B, C))
    check("A ⊆ A ∪ D", subset(A, union(A, D)))
    check("A ∩ D ⊆ A", subset(intersection(A, D), A))
    check("A \\ D ⊆ A", subset(difference(A, D), A))


def demo_cartesian():
    section("4. 卡氏積與冪集")
    A = Set_from([1, 2])
    B = Set_from(["a", "b"])
    product = cartesian(A, B)

    print(f"A × B = {product}")
    print(f"|A × B| = {len(product._elems)} = |A| * |B| = {len(A._elems) * len(B._elems)}")
    print()
    print("冪集大小：|P(S)| = 2^|S|")
    for n in range(5):
        S = Set_from(range(n))
        P = power_set(S)
        print(f"  |S|={n}  |P(S)|={len(P._elems):>2}  2^{n}={2 ** n}")


def demo_complement_caveat():
    section("5. 注意：lean4py 的 complement 只是佔位符")
    A = Set_from([1, 2, 3])
    print(f"A       = {A}")
    print("真正的補集需要一個全集 U，定義成 U \\ A；")
    print("lean4py 的 complement(A) 目前直接回傳 A，因此不要拿它證 De Morgan。")


def main():
    print("HW13 / 範例 4：集合")
    demo_basic()
    demo_laws()
    demo_subset()
    demo_cartesian()
    demo_complement_caveat()
    print()
    print("完成：有限集合的恆等式可以用窮舉檢查；無限集合就需要真正的證明。")


if __name__ == "__main__":
    main()
