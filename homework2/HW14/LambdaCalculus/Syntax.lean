/-!
# Lambda Calculus Syntax (de Bruijn Indices)

Defines the abstract syntax of the untyped Lambda Calculus using de Bruijn indices,
along with pretty-printing, index shifting, and capture-avoiding substitution.
-/

namespace LambdaCalculus

/-- Untyped Lambda Calculus terms using de Bruijn indices. -/
inductive Term : Type where
  | var : Nat → Term
  | lam : Term → Term
  | app : Term → Term → Term
  deriving Repr, DecidableEq, BEq

namespace Term

/-- Pretty-print a lambda term using de Bruijn notation. -/
def toString : Term → String
  | var k => s!"#{k}"
  | lam body => s!"(λ. {toString body})"
  | app t1 t2 => s!"({toString t1} {toString t2})"

instance : ToString Term := ⟨Term.toString⟩

/-- Shift all free variables with index `≥ c` up by `d`. -/
def shiftUp (d : Nat) (c : Nat) : Term → Term
  | var k => if k ≥ c then var (k + d) else var k
  | lam body => lam (shiftUp d (c + 1) body)
  | app t1 t2 => app (shiftUp d c t1) (shiftUp d c t2)

/-- Shift all free variables with index `≥ c` down by `d`. -/
def shiftDown (d : Nat) (c : Nat) : Term → Term
  | var k => if k ≥ c then var (k - d) else var k
  | lam body => lam (shiftDown d (c + 1) body)
  | app t1 t2 => app (shiftDown d c t1) (shiftDown d c t2)

/-- Capture-avoiding substitution `[j ↦ s] t`. -/
def subst (j : Nat) (s : Term) : Term → Term
  | var k => if k == j then s else var k
  | lam body => lam (subst (j + 1) (shiftUp 1 0 s) body)
  | app t1 t2 => app (subst j s t1) (subst j s t2)

/-- Beta-reduction substitution: substitutes `s` for `#0` in `body` and shifts down. -/
def betaSubst (s : Term) (body : Term) : Term :=
  shiftDown 1 0 (subst 0 (shiftUp 1 0 s) body)

end Term

end LambdaCalculus
