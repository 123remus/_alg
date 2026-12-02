#!/usr/bin/env python3
"""HW13 範例 1：用 lean4py 玩命題邏輯。

Lean 的「命題即型別、證明即程式」在 lean4py 裡被簡化成：
  - Prop(...)            表示一個命題
  - Theorem(...)         把「定理名稱 + 命題 + 證明步驟」包起來
  - truth_table_prove()  用真值表檢查命題是否恆真
  - tableau_prove()      用語意 tableau 檢查命題是否恆真

注意：Theorem 只是把 tactic 步驟記錄下來，不會自動檢查；
真正負責任的檢查器是 truth_table_prove / tableau_prove。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lean4py.logic import (
    Prop, implies, and_, or_, not_, iff,
    Theorem, assume, have, apply, exact,
)
from lean4py.prover import (
    truth_table_prove, tableau_prove, find_counterexample, is_satisfiable,
)


def section(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def pretty(value):
    if isinstance(value, Prop):
        return value.name
    return repr(value)


def show_theorem(theorem):
    print(f"theorem {theorem.name} : {theorem.prop.name}")
    for step in theorem.proof:
        args = ", ".join(pretty(a) for a in step.args)
        print(f"  {step.tactic}" + (f" {args}" if args else ""))


def demo_propositions():
    section("1. 命題與邏輯聯結詞")
    p, q = Prop("p"), Prop("q")

    print(f"p            = {p}")
    print(f"p → q        = {implies(p, q)}")
    print(f"p ∧ q        = {and_(p, q)}")
    print(f"p ∨ q        = {or_(p, q)}")
    print(f"¬p           = {not_(p)}")
    print(f"p ↔ q        = {iff(p, q)}")
    print()
    print("Python 運算子也可以直接用：")
    print(f"p >> q       = {p >> q}")
    print(f"p & q        = {p & q}")
    print(f"p | q        = {p | q}")
    print(f"~p           = {~p}")


def demo_proof_scripts():
    section("2. Lean 風格的證明腳本（lean4py 只記錄步驟）")
    p, q = Prop("p"), Prop("q")

    identity = Theorem(
        "identity",
        implies(p, p),
        [assume("hp", p), exact(p)],
    )
    and_elim_left = Theorem(
        "and_elim_left",
        implies(and_(p, q), p),
        [assume("h", and_(p, q)), exact(p)],
    )
    and_elim_right = Theorem(
        "and_elim_right",
        implies(and_(p, q), q),
        [assume("h", and_(p, q)), exact(q)],
    )
    modus_ponens = Theorem(
        "modus_ponens",
        implies(and_(p, implies(p, q)), q),
        [
            assume("h", and_(p, implies(p, q))),
            have("hp", p, from_="h"),
            have("hpq", implies(p, q), from_="h"),
            apply("hpq"),
            exact(p),
        ],
    )

    for theorem in [identity, and_elim_left, and_elim_right, modus_ponens]:
        show_theorem(theorem)
        print()


def demo_checkers():
    section("3. 把命題交給檢查器：真值表 vs. 語意 tableau")
    p, q, r = Prop("p"), Prop("q"), Prop("r")

    candidates = [
        ("p → p", implies(p, p)),
        ("(p ∧ q) → p", implies(and_(p, q), p)),
        ("modus ponens", implies(and_(p, implies(p, q)), q)),
        ("排中律 p ∨ ¬p", or_(p, not_(p))),
        ("De Morgan 1", iff(not_(and_(p, q)), or_(not_(p), not_(q)))),
        ("De Morgan 2", iff(not_(or_(p, q)), and_(not_(p), not_(q)))),
        ("逆否命題", iff(implies(p, q), implies(not_(q), not_(p)))),
        ("三段論", implies(and_(implies(p, q), implies(q, r)), implies(p, r))),
        ("p → q（不成立）", implies(p, q)),
        ("(p → q) → (q → p)（不成立）", implies(implies(p, q), implies(q, p))),
    ]

    print(f"{'命題':<34}{'真值表':<8}{'tableau':<9}反例")
    print("-" * 68)
    for name, formula in candidates:
        tt = truth_table_prove(formula)
        tab = tableau_prove(formula)
        ce = find_counterexample(formula)
        print(f"{name:<34}{str(tt):<8}{str(tab):<9}{ce if ce is not None else '—'}")


def demo_counterexample():
    section("4. 反例與可滿足性")
    p, q = Prop("p"), Prop("q")

    print(f"p → q 是恆真嗎？        {truth_table_prove(implies(p, q))}")
    print(f"p → q 的反例：          {find_counterexample(implies(p, q))}")
    print(f"p ∧ ¬p 可滿足嗎？       {is_satisfiable(and_(p, not_(p)))}")
    print(f"p ∨ q 可滿足嗎？        {is_satisfiable(or_(p, q))}")
    print()
    print("反例的意義：只要找到一組真假指派讓命題為假，")
    print("這個「定理」就被推翻了；這正是 Lean 編譯器把關的方式。")


def main():
    print("HW13 / 範例 1：命題邏輯")
    demo_propositions()
    demo_proof_scripts()
    demo_checkers()
    demo_counterexample()
    print()
    print("完成：lean4py 的定理物件只負責「記錄」，prover 才負責「判定」。")


if __name__ == "__main__":
    main()
