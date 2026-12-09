import LambdaCalculus.Semantics

/-!
# Combinators and Church Encodings

Defines classic SKI combinators, the non-terminating term Ω, Church Booleans,
Church Numerals, arithmetic operations, and machine-checked reduction theorems.
-/

namespace LambdaCalculus

open Term

/-! ## Classic Combinators -/

/-- Identity combinator `I = λx. x`. -/
def combI : Term := lam (var 0)

/-- Constant combinator `K = λx. λy. x`. -/
def combK : Term := lam (lam (var 1))

/-- Substitution combinator `S = λx. λy. λz. x z (y z)`. -/
def combS : Term :=
  lam (lam (lam (app (app (var 2) (var 0)) (app (var 1) (var 0)))))

/-- Divergent term `Ω = (λx. x x) (λx. x x)`. -/
def omega : Term :=
  let w := lam (app (var 0) (var 0))
  app w w

/-- `Ω` reduces to itself in a single β-reduction step. -/
theorem omega_step : Step omega omega := by
  exact Step.beta (app (var 0) (var 0)) (lam (app (var 0) (var 0)))

/-! ## Church Booleans -/

/-- Church boolean `true = λt. λf. t`. -/
def cTrue : Term := lam (lam (var 1))

/-- Church boolean `false = λt. λf. f`. -/
def cFalse : Term := lam (lam (var 0))

/-- Church conditional `if = λb. λt. λf. b t f`. -/
def cIf : Term :=
  lam (lam (lam (app (app (var 2) (var 1)) (var 0))))

/-- Church negation `not = λb. λt. λf. b f t`. -/
def cNot : Term :=
  lam (lam (lam (app (app (var 2) (var 0)) (var 1))))

/-- Church conjunction `and = λp. λq. p q p`. -/
def cAnd : Term :=
  lam (lam (app (app (var 1) (var 0)) (var 1)))

/-- Church disjunction `or = λp. λq. p p q`. -/
def cOr : Term :=
  lam (lam (app (app (var 1) (var 1)) (var 0)))

/-! ## Church Numerals -/

/-- Helper to apply `f` to `x` `n` times: `f (f (... x))`. -/
def iterApp : Nat → Term → Term → Term
  | 0, _, x => x
  | n + 1, f, x => app f (iterApp n f x)

/-- Church numeral `n = λf. λx. f^n x`. -/
def cNat (n : Nat) : Term :=
  lam (lam (iterApp n (var 1) (var 0)))

def cZero : Term := cNat 0
def cOne : Term := cNat 1
def cTwo : Term := cNat 2
def cThree : Term := cNat 3

/-- Church successor `succ = λn. λf. λx. f (n f x)`. -/
def cSucc : Term :=
  lam (lam (lam (app (var 1) (app (app (var 2) (var 1)) (var 0)))))

/-- Church addition `add = λm. λn. λf. λx. m f (n f x)`. -/
def cAdd : Term :=
  lam (lam (lam (lam (app (app (var 3) (var 1)) (app (app (var 2) (var 1)) (var 0))))))

/-- Church multiplication `mul = λm. λn. λf. m (n f)`. -/
def cMul : Term :=
  lam (lam (lam (app (var 2) (app (var 1) (var 0)))))

/-- Decode a normal-form Church numeral back into a Lean `Nat`, if possible. -/
def decodeNat : Term → Option Nat
  | lam (lam body) => go body
  | _ => none
where
  go : Term → Option Nat
    | var 0 => some 0
    | app (var 1) rest => (go rest).map (· + 1)
    | _ => none

/-! ## Formal Verification Theorems -/

private theorem prove_eval {t u : Term} (fuel : Nat) (h : eval fuel t = u) :
    MultiStep t u := by
  rw [← h]
  exact eval_sound fuel t

theorem cNot_true : MultiStep (app cNot cTrue) cFalse :=
  prove_eval 20 rfl

theorem cNot_false : MultiStep (app cNot cFalse) cTrue :=
  prove_eval 20 rfl

theorem cAnd_true_false : MultiStep (app (app cAnd cTrue) cFalse) cFalse :=
  prove_eval 20 rfl

theorem cAnd_true_true : MultiStep (app (app cAnd cTrue) cTrue) cTrue :=
  prove_eval 20 rfl

theorem cOr_false_true : MultiStep (app (app cOr cFalse) cTrue) cTrue :=
  prove_eval 20 rfl

theorem cSucc_two : MultiStep (app cSucc cTwo) cThree :=
  prove_eval 30 rfl

theorem cAdd_one_two : MultiStep (app (app cAdd cOne) cTwo) cThree :=
  prove_eval 50 rfl

theorem cMul_two_three : MultiStep (app (app cMul cTwo) cThree) (cNat 6) :=
  prove_eval 80 rfl

end LambdaCalculus
