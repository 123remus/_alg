/-!
  HW13：真正的 Lean 4 對照範例（只用 core Lean，不需要 Mathlib）

  這個資料夾是「真 Lean」的參考，和 lean4py 的 Python 範例互相對照。
  安裝 Lean 4 後可以這樣檢查：

      cd homework2/HW13/lean
      lean HW13.lean

  若沒有輸出任何錯誤，代表每一條定理都被 Lean 的 kernel 接受。
-/

namespace HW13

/-- 恆等函數：若 p 成立，則 p 成立。 -/
theorem id_imp (p : Prop) : p → p := by
  intro h
  exact h

/-- 交換律：p ∧ q 推出 q ∧ p。 -/
theorem and_comm (p q : Prop) : p ∧ q → q ∧ p := by
  intro h
  exact ⟨h.2, h.1⟩

/-- Modus ponens：(p → q) 且 p，推出 q。 -/
theorem modus_ponens (p q : Prop) : (p → q) → p → q := by
  intro hpq hp
  exact hpq hp

/-- 或的交換律：p ∨ q 推出 q ∨ p。 -/
theorem or_comm (p q : Prop) : p ∨ q → q ∨ p := by
  intro h
  cases h with
  | inl hp => exact Or.inr hp
  | inr hq => exact Or.inl hq

/-- Gemini 回答裡的例子：已知「p 且 q」，證明「q 且 p」。 -/
example (p q : Prop) (h : p ∧ q) : q ∧ p := by
  constructor
  · exact h.2
  · exact h.1

/-- 自然數的 n + 0 = n，由 Nat.add 的定義直接成立。 -/
theorem add_zero' (n : Nat) : n + 0 = n := rfl

end HW13
