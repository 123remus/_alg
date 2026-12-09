import LambdaCalculus

open LambdaCalculus
open LambdaCalculus.Term

def printEval (label : String) (t : Term) (fuel : Nat := 100) : IO Unit := do
  let res := eval fuel t
  IO.println s!"[{label}]"
  IO.println s!"  Term:   {t}"
  IO.println s!"  Result: {res}"
  match decodeNat res with
  | some n => IO.println s!"  As Nat: {n}"
  | none =>
    if res == cTrue then
      IO.println "  As Bool: true"
    else if res == cFalse then
      IO.println "  As Bool: false"
    else
      pure ()
  IO.println ""

def main : IO Unit := do
  IO.println "=== Untyped Lambda Calculus in Lean 4 ==="
  IO.println ""

  printEval "not true" (app cNot cTrue)
  printEval "and true false" (app (app cAnd cTrue) cFalse)
  printEval "or false true" (app (app cOr cFalse) cTrue)
  printEval "succ 2" (app cSucc cTwo)
  printEval "1 + 2" (app (app cAdd cOne) cTwo)
  printEval "2 * 3" (app (app cMul cTwo) cThree)

  IO.println "[Reduction trace for (not true)]"
  for step in evalTrace 20 (app cNot cTrue) do
    IO.println s!"  -> {step}"
