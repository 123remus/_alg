#!/usr/bin/env python3
"""HW13 的單元測試。

執行：
    cd homework2/HW13
    python3 -m unittest -v test_hw13.py
"""

import itertools
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from lean4py.logic import (
    Prop, implies, and_, or_, not_, iff,
    Theorem, assume, have, apply, exact,
)
from lean4py.prover import (
    truth_table_prove, tableau_prove, find_counterexample, is_satisfiable,
)
from lean4py.nat import nat, succ, pred, nat_add, nat_mul, NatInduction
from lean4py.algebra import Magma, Group, AbelianGroup, Ring
from lean4py.sets import (
    Set_from, empty_set, union, intersection, difference,
    subset, cartesian, power_set,
)


class TestLogic(unittest.TestCase):
    def setUp(self):
        self.p = Prop("p")
        self.q = Prop("q")
        self.r = Prop("r")

    def test_prop_equality_is_name_based(self):
        self.assertEqual(Prop("p"), Prop("p"))
        self.assertNotEqual(Prop("p"), Prop("q"))

    def test_connectives_shape(self):
        f = implies(and_(self.p, self.q), or_(self.p, not_(self.q)))
        self.assertIn("→", f.name)
        self.assertIn("∧", f.name)
        self.assertIn("∨", f.name)

    def test_identity_is_valid(self):
        self.assertTrue(truth_table_prove(implies(self.p, self.p)))
        self.assertTrue(tableau_prove(implies(self.p, self.p)))

    def test_excluded_middle_is_valid(self):
        f = or_(self.p, not_(self.p))
        self.assertTrue(truth_table_prove(f))
        self.assertTrue(tableau_prove(f))

    def test_modus_ponens_is_valid(self):
        f = implies(and_(self.p, implies(self.p, self.q)), self.q)
        self.assertTrue(truth_table_prove(f))
        self.assertTrue(tableau_prove(f))

    def test_de_morgan(self):
        f1 = iff(not_(and_(self.p, self.q)), or_(not_(self.p), not_(self.q)))
        f2 = iff(not_(or_(self.p, self.q)), and_(not_(self.p), not_(self.q)))
        for f in (f1, f2):
            self.assertTrue(truth_table_prove(f))
            self.assertTrue(tableau_prove(f))

    def test_contrapositive(self):
        f = iff(implies(self.p, self.q), implies(not_(self.q), not_(self.p)))
        self.assertTrue(truth_table_prove(f))
        self.assertTrue(tableau_prove(f))

    def test_hypothetical_syllogism(self):
        f = implies(
            and_(implies(self.p, self.q), implies(self.q, self.r)),
            implies(self.p, self.r),
        )
        self.assertTrue(truth_table_prove(f))
        self.assertTrue(tableau_prove(f))

    def test_invalid_p_implies_q(self):
        f = implies(self.p, self.q)
        self.assertFalse(truth_table_prove(f))
        self.assertFalse(tableau_prove(f))
        self.assertEqual(find_counterexample(f), {"p": True, "q": False})

    def test_invalid_converse(self):
        f = implies(implies(self.p, self.q), implies(self.q, self.p))
        self.assertFalse(truth_table_prove(f))
        self.assertIsNotNone(find_counterexample(f))

    def test_contradiction_unsatisfiable(self):
        self.assertFalse(is_satisfiable(and_(self.p, not_(self.p))))
        self.assertTrue(is_satisfiable(or_(self.p, self.q)))

    def test_truth_table_and_tableau_agree(self):
        formulas = [
            implies(self.p, self.p),
            or_(self.p, not_(self.p)),
            implies(and_(self.p, implies(self.p, self.q)), self.q),
            iff(not_(and_(self.p, self.q)), or_(not_(self.p), not_(self.q))),
            implies(self.p, self.q),
            implies(implies(self.p, self.q), implies(self.q, self.p)),
            and_(self.p, not_(self.p)),
        ]
        for f in formulas:
            self.assertEqual(truth_table_prove(f), tableau_prove(f), f.name)


class TestNaturalNumbers(unittest.TestCase):
    def test_succ_and_pred(self):
        self.assertEqual(succ(nat(4)), nat(5))
        self.assertEqual(pred(nat(5)), nat(4))
        self.assertEqual(pred(nat(0)), nat(0))

    def test_arithmetic(self):
        self.assertEqual(nat_add(nat(2), nat(3)), nat(5))
        self.assertEqual(nat_mul(nat(2), nat(3)), nat(6))

    def test_induction_zero_add(self):
        predicate = lambda k: nat_add(nat(0), k) == k
        for n in range(11):
            self.assertTrue(NatInduction.prove(predicate, nat(n)))

    def test_induction_mul_one(self):
        predicate = lambda k: nat_mul(k, nat(1)) == k
        for n in range(11):
            self.assertTrue(NatInduction.prove(predicate, nat(n)))

    def test_induction_detects_false_claim(self):
        predicate = lambda k: nat_add(k, nat(0)) == nat_add(k, nat(1))
        for n in range(5):
            self.assertFalse(NatInduction.prove(predicate, nat(n)))


class TestAlgebra(unittest.TestCase):
    def test_z5_is_abelian_group(self):
        Z5 = AbelianGroup(
            "Z5", set(range(5)),
            lambda a, b: (a + b) % 5, 0,
            lambda a: (5 - a) % 5,
        )
        self.assertTrue(Z5.is_group())
        self.assertTrue(Z5.is_abelian())

    def test_z6_is_ring(self):
        Z6 = Ring(
            "Z6", set(range(6)),
            lambda a, b: (a + b) % 6, 0,
            lambda a: (6 - a) % 6,
            lambda a, b: (a * b) % 6, 1,
        )
        self.assertTrue(Z6.is_ring())

    def test_s3_is_non_abelian_group(self):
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
        self.assertTrue(S3.is_group())
        self.assertFalse(S3.is_abelian())

    def test_subtraction_not_associative(self):
        Sub = Magma("Sub", set(range(-3, 4)), lambda a, b: a - b)
        self.assertFalse(Sub.is_associative())


class TestSets(unittest.TestCase):
    def setUp(self):
        self.A = Set_from([1, 2, 3])
        self.B = Set_from([2, 3, 4])
        self.C = Set_from([3, 4, 5])

    def test_union_commutative(self):
        self.assertEqual(union(self.A, self.B), union(self.B, self.A))

    def test_distributive_laws(self):
        self.assertEqual(
            intersection(self.A, union(self.B, self.C)),
            union(intersection(self.A, self.B), intersection(self.A, self.C)),
        )
        self.assertEqual(
            union(self.A, intersection(self.B, self.C)),
            intersection(union(self.A, self.B), union(self.A, self.C)),
        )

    def test_subset_relations(self):
        self.assertTrue(subset(self.A, union(self.A, self.B)))
        self.assertTrue(subset(intersection(self.A, self.B), self.A))
        self.assertTrue(subset(difference(self.A, self.B), self.A))

    def test_cartesian_size(self):
        product = cartesian(Set_from([1, 2]), Set_from(["a", "b", "c"]))
        self.assertEqual(len(product._elems), 6)

    def test_power_set_size(self):
        for n in range(5):
            self.assertEqual(len(power_set(Set_from(range(n)))._elems), 2 ** n)

    def test_empty_set(self):
        self.assertEqual(len(cartesian(self.A, empty_set())._elems), 0)


class TestTheoremObject(unittest.TestCase):
    def test_theorem_records_proof_steps(self):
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
        self.assertEqual(theorem.name, "modus_ponens")
        self.assertEqual(len(theorem.proof), 5)
        self.assertEqual(theorem.proof[0].tactic, "assume")
        self.assertEqual(theorem.proof[-1].tactic, "exact")


if __name__ == "__main__":
    unittest.main(verbosity=2)
