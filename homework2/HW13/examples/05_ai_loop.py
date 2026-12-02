#!/usr/bin/env python3
"""HW13 範例 5：AI 提案，kernel 把關。

大型語言模型很會「看起來很合理地」寫數學，但也會產生幻覺。
Lean 的角色就是客觀的裁判：把 AI 寫的證明丟進編譯器，
過了才算數。這個範例用 lean4py 的 prover 模擬這個流程。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lean4py.logic import (
    Prop, implies, and_, or_, not_, iff,
    Theorem, assume, have, apply, exact,
)
from lean4py.prover import truth_table_prove, tableau_prove, find_counterexample


def section(title):
    print()
    print("=" * 68)
    print(title)
    print("=" * 68)


def demo_ai_candidates():
    section("1. AI 提出一批「定理」，交給 kernel 判定")
    p, q, r = Prop("p"), Prop("q"), Prop("r")

    candidates = [
        ("AI 說：p → p 是定理", implies(p, p), True),
        ("AI 說：p → (q → p) 是定理", implies(p, implies(q, p)), True),
        ("AI 說：(p ∧ q) → p 是定理", implies(and_(p, q), p), True),
        ("AI 說：p → (p ∧ q) 是定理", implies(p, and_(p, q)), False),
        ("AI 說：(p → q) → (q → p) 是定理", implies(implies(p, q), implies(q, p)), False),
        ("AI 說：¬(p ∧ q) ↔ (¬p ∨ ¬q)", iff(not_(and_(p, q)), or_(not_(p), not_(q))), True),
        ("AI 說：(p → q) ∧ (q → r) → (p → r)",
         implies(and_(implies(p, q), implies(q, r)), implies(p, r)), True),
    ]

    print(f"{'AI 的宣稱':<40}{'AI':<6}{'kernel':<9}反例")
    print("-" * 76)
    accepted = rejected = 0
    for claim, formula, ai_says in candidates:
        result = truth_table_prove(formula)
        ce = find_counterexample(formula)
        if result:
            accepted += 1
        else:
            rejected += 1
        print(f"{claim:<40}{str(ai_says):<6}{str(result):<9}{ce if ce is not None else '—'}")

    print()
    print(f"kernel 接受 {accepted} 個，拒絕 {rejected} 個。")
    print("被拒絕的項目不是『AI 不夠努力』，而是命題本身不成立；")
    print("反例就是最直接的反駁。")


def demo_ai_proof_script():
    section("2. AI 不只要會『說』，還要會『寫證明腳本』")
    p, q = Prop("p"), Prop("q")

    theorem = Theorem(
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

    print(f"AI 產生的定理：theorem {theorem.name} : {theorem.prop.name}")
    for step in theorem.proof:
        print(f"  {step}")
    print()
    print("注意：lean4py 的 prover 只檢查『命題』，不檢查上面的證明步驟。")
    print("真正的 Lean 會把每一步 tactic 展開成證明項，交給 kernel 做型別檢查；")
    print("所以就算 AI 亂寫證明步驟，Lean 也不會放行。")


def demo_kernel_is_the_judge():
    section("3. 為什麼 AI 數學需要 Lean")
    p, q = Prop("p"), Prop("q")

    print("沒有 kernel 時：")
    print("  AI：『(p → q) → (q → p) 很對稱，顯然成立。』")
    print("  人：可能被說服，也可能懶得檢查。")
    print()
    print("有 kernel 時：")
    print(f"  真值表：{truth_table_prove(implies(implies(p, q), implies(q, p)))}")
    print(f"  反例：  {find_counterexample(implies(implies(p, q), implies(q, p)))}")
    print("  結論：  命題不成立，退件。")
    print()
    print("這就是 AlphaProof 等系統的策略：讓 LLM 負責猜，讓 Lean 負責驗。")


def main():
    print("HW13 / 範例 5：AI + kernel")
    demo_ai_candidates()
    demo_ai_proof_script()
    demo_kernel_is_the_judge()
    print()
    print("完成：AI 可以加速探索，但只有 kernel 能給出『絕對正確』的保證。")


if __name__ == "__main__":
    main()
