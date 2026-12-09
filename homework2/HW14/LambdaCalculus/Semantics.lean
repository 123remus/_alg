import LambdaCalculus.Syntax

/-!
# Lambda Calculus Operational Semantics

Defines single-step and multi-step β-reduction relations, normal forms,
a normal-order evaluator, and formal soundness proofs.
-/

namespace LambdaCalculus

open Term

/-- Single-step full β-reduction relation. -/
inductive Step : Term → Term → Prop where
  | beta (body arg : Term) :
      Step (app (lam body) arg) (betaSubst arg body)
  | appL {t1 t1' t2 : Term} :
      Step t1 t1' → Step (app t1 t2) (app t1' t2)
  | appR {t1 t2 t2' : Term} :
      Step t2 t2' → Step (app t1 t2) (app t1 t2')
  | lam {body body' : Term} :
      Step body body' → Step (lam body) (lam body')

/-- Multi-step β-reduction (reflexive-transitive closure of `Step`). -/
inductive MultiStep : Term → Term → Prop where
  | refl (t : Term) : MultiStep t t
  | step {t1 t2 t3 : Term} : Step t1 t2 → MultiStep t2 t3 → MultiStep t1 t3

namespace MultiStep

/-- A single reduction step is a multi-step reduction. -/
theorem single {t1 t2 : Term} (h : Step t1 t2) : MultiStep t1 t2 :=
  MultiStep.step h (MultiStep.refl t2)

/-- Transitivity of multi-step β-reduction. -/
theorem trans {t1 t2 t3 : Term} (h1 : MultiStep t1 t2) (h2 : MultiStep t2 t3) :
    MultiStep t1 t3 := by
  induction h1 with
  | refl _ => exact h2
  | step hs _ ih => exact MultiStep.step hs (ih h2)

end MultiStep

/-- A term is in normal form if no β-reduction step applies to it. -/
def IsNormalForm (t : Term) : Prop :=
  ∀ t', ¬ Step t t'

/-- Single-step normal-order (leftmost-outermost) β-reducer. -/
def step? : Term → Option Term
  | var _ => none
  | lam body =>
    match step? body with
    | some body' => some (lam body')
    | none => none
  | app (lam body) arg => some (betaSubst arg body)
  | app t1 t2 =>
    match step? t1 with
    | some t1' => some (app t1' t2)
    | none =>
      match step? t2 with
      | some t2' => some (app t1 t2')
      | none => none

/-- Multi-step normal-order evaluator with a fuel bound. -/
def eval : Nat → Term → Term
  | 0, t => t
  | fuel + 1, t =>
    match step? t with
    | some t' => eval fuel t'
    | none => t

/-- Returns the sequence of terms produced during normal-order reduction. -/
def evalTrace : Nat → Term → List Term
  | 0, t => [t]
  | fuel + 1, t =>
    match step? t with
    | some t' => t :: evalTrace fuel t'
    | none => [t]

/-- Soundness of `step?`: any step produced by `step?` is a valid `Step`. -/
theorem step?_sound : ∀ {t t' : Term}, step? t = some t' → Step t t'
  | var _, _, h => by simp [step?] at h
  | lam body, t', h => by
    simp [step?] at h
    cases hbody : step? body with
    | none => simp [hbody] at h
    | some body' =>
      simp [hbody] at h
      subst h
      exact Step.lam (step?_sound hbody)
  | app (lam body) arg, t', h => by
    simp [step?] at h
    subst h
    exact Step.beta body arg
  | app (var k) t2, t', h => by
    simp [step?] at h
    cases ht2 : step? t2 with
    | none => simp [ht2] at h
    | some t2' =>
      simp [ht2] at h
      subst h
      exact Step.appR (step?_sound ht2)
  | app (app a b) t2, t', h => by
    simp [step?] at h
    cases ht1 : step? (app a b) with
    | some t1' =>
      simp [ht1] at h
      subst h
      exact Step.appL (step?_sound ht1)
    | none =>
      simp [ht1] at h
      cases ht2 : step? t2 with
      | none => simp [ht2] at h
      | some t2' =>
        simp [ht2] at h
        subst h
        exact Step.appR (step?_sound ht2)

/-- Soundness of `eval`: the result of `eval` is reachable via `MultiStep`. -/
theorem eval_sound (fuel : Nat) (t : Term) : MultiStep t (eval fuel t) := by
  induction fuel generalizing t with
  | zero => exact MultiStep.refl t
  | succ n ih =>
    simp [eval]
    cases hs : step? t with
    | none => exact MultiStep.refl t
    | some t' => exact MultiStep.step (step?_sound hs) (ih t')

end LambdaCalculus
