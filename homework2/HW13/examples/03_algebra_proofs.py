#!/usr/bin/env python3
"""HW13 範例 3：代數結構的公理檢查。

Lean 用 type class 描述「群、環、體」等結構：
  class Group (G : Type) where
    mul : G → G → G
    one : G
    inv : G → G
    mul_assoc : ...
    one_mul : ...
    mul_one : ...
    inv_mul_cancel : ...

lean4py 則用 Python 類別 + 有限載體 (carrier) 的窮舉檢查：
對 carrier 裡所有元素測試封閉性、結合律、單位元、反元素。
因為 carrier 是有限的，窮舉檢查就是該有限結構的完整證明。
"""

import itertools
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lean4py.algebra import (
    Magma, Semigroup, Monoid, Group, AbelianGroup, Ring,
)


def section(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def print_group_axioms(name, G):
    print(f"{name}")
    print(f"  carrier size    : {len(G.carrier)}")
    print(f"  closed          : {G.is_closed()}")
    print(f"  associative     : {G.is_associative()}")
    print(f"  identity        : {G.has_identity()}  (e = {G.identity})")
    print(f"  inverses        : {G.has_inverses()}")
    print(f"  is_group        : {G.is_group()}")
    print(f"  is_abelian      : {G.is_abelian()}")


def demo_z5():
    section("1. Z5 = ({0,1,2,3,4}, + mod 5)：交換群")
    Z5 = AbelianGroup(
        "Z5",
        set(range(5)),
        lambda a, b: (a + b) % 5,
        0,
        lambda a: (5 - a) % 5,
    )
    print_group_axioms("Z5", Z5)
    print()
    print("加法表：")
    print("      " + "".join(f"{j:>4}" for j in range(5)))
    for i in range(5):
        row = "".join(f"{(i + j) % 5:>4}" for j in range(5))
        print(f"{i:>4}  {row}")


def demo_z6_ring():
    section("2. Z6 = ({0,...,5}, +, *)：環")
    Z6 = Ring(
        "Z6",
        set(range(6)),
        lambda a, b: (a + b) % 6,
        0,
        lambda a: (6 - a) % 6,
        lambda a, b: (a * b) % 6,
        1,
    )
    print(f"加法交換群 : {Z6.is_abelian_group()}")
    print(f"乘法封閉   : {Z6.is_closed_under(Z6.mul)}")
    print(f"乘法結合   : {Z6.is_associative_under(Z6.mul)}")
    print(f"左分配律   : {Z6.is_left_distributive()}")
    print(f"右分配律   : {Z6.is_right_distributive()}")
    print(f"is_ring    : {Z6.is_ring()}")


def demo_s3():
    section("3. S3（三個元素的排列群）：非交換群")

    def compose(a, b):
        return tuple(a[b[i]] for i in range(3))

    def inverse(a):
        return tuple(a.index(i) for i in range(3))

    S3 = Group(
        "S3",
        set(itertools.permutations(range(3))),
        compose,
        (0, 1, 2),
        inverse,
    )
    print_group_axioms("S3", S3)

    for a, b in itertools.permutations(S3.carrier, 2):
        if compose(a, b) != compose(b, a):
            print()
            print("非交換的見證：")
            print(f"  a       = {a}")
            print(f"  b       = {b}")
            print(f"  a ∘ b   = {compose(a, b)}")
            print(f"  b ∘ a   = {compose(b, a)}")
            break


def demo_not_associative():
    section("4. 反例：(Z, -) 不是半群")
    Sub = Magma("Sub", set(range(-3, 4)), lambda a, b: a - b)
    print(f"封閉     : {Sub.is_closed()}")
    print(f"結合律   : {Sub.is_associative()}")
    a, b, c = 1, 2, 3
    print()
    print(f"取 a={a}, b={b}, c={c}：")
    print(f"  (a - b) - c = {(a - b) - c}")
    print(f"  a - (b - c) = {a - (b - c)}")
    print("  兩者不相等，所以減法不滿足結合律，不是半群。")


def main():
    print("HW13 / 範例 3：代數結構")
    demo_z5()
    demo_z6_ring()
    demo_s3()
    demo_not_associative()
    print()
    print("完成：有限載體上的窮舉檢查，就是 Lean 公理證明的迷你版。")


if __name__ == "__main__":
    main()
