import math
import unittest
from fractions import Fraction

from qobfusc.core import (
    EXAMPLE_MATRICES,
    correction_census,
    correction_is_pauli,
    deutsch_jozsa_census,
    dilation_gauge,
    distinct_query_unitaries,
    negligible_vs_poly,
    oracle_census,
    owf_guess,
    phase_dist_sq,
    phase_error_metrics,
    phase_orbit,
    phase_orbit_census,
    program_census,
    query_group_table,
    reusable_state_packing,
    reuse_failure,
    reuse_union_bound,
    teleport_resources,
    walsh_census,
    walsh_probs,
)


class TestPhaseOrbits(unittest.TestCase):
    def test_orbit_pairs(self):
        self.assertEqual(phase_orbit(1, 8), frozenset({1, 7}))
        self.assertEqual(phase_orbit(0, 8), frozenset({0}))
        self.assertEqual(phase_orbit(4, 8), frozenset({4}))

    def test_census_n8(self):
        c = phase_orbit_census(8)
        self.assertEqual((c["orbits"], c["fixed"], c["pairs"]), (5, 2, 3))
        self.assertEqual(c["guess_prob"], Fraction(5, 8))
        self.assertEqual(c["remaining_bits"], Fraction(3, 4))

    def test_guess_tends_to_half(self):
        self.assertEqual(phase_orbit_census(256)["guess_prob"],
                         Fraction(129, 256))
        self.assertEqual(phase_orbit_census(256)["remaining_bits"],
                         Fraction(127, 128))

    def test_dist_sq_rational(self):
        self.assertEqual(phase_dist_sq(0, 8), Fraction(0))
        self.assertEqual(phase_dist_sq(2, 8), Fraction(1, 2))
        self.assertEqual(phase_dist_sq(4, 8), Fraction(1))
        self.assertEqual(phase_dist_sq(1, 6), Fraction(1, 4))
        self.assertEqual(phase_dist_sq(1, 3), Fraction(3, 4))

    def test_dist_sq_float_case(self):
        self.assertAlmostEqual(phase_dist_sq(1, 8),
                               math.sin(math.pi / 8) ** 2)


class TestQueryGroup(unittest.TestCase):
    def test_klein_four(self):
        t = query_group_table()
        for op in ("forward", "inverse", "conjugate", "transpose"):
            self.assertEqual(t[("forward", op)], op)
            self.assertEqual(t[(op, op)], "forward")
        self.assertEqual(t[("conjugate", "transpose")], "inverse")
        self.assertEqual(t[("conjugate", "inverse")], "transpose")
        self.assertEqual(t[("transpose", "inverse")], "conjugate")

    def test_collapse_patterns(self):
        self.assertEqual(distinct_query_unitaries(
            EXAMPLE_MATRICES["S_gate"]), 2)
        self.assertEqual(distinct_query_unitaries(
            EXAMPLE_MATRICES["Hadamard"]), 1)
        self.assertEqual(distinct_query_unitaries(
            EXAMPLE_MATRICES["real_rotation"]), 2)
        self.assertEqual(distinct_query_unitaries(
            EXAMPLE_MATRICES["generic_complex"]), 4)


class TestTeleportation(unittest.TestCase):
    def test_pauli_correction_iff_clifford_diagonal(self):
        self.assertEqual(correction_census(8)["pauli_k"], [0, 2, 4, 6])
        self.assertFalse(correction_is_pauli(1, 8))   # T gate
        self.assertTrue(correction_is_pauli(2, 8))    # S gate
        self.assertEqual(correction_census(16)["pauli_count"], 4)

    def test_resources(self):
        r = teleport_resources(gates=100, non_clifford=20, uses=1000)
        self.assertEqual(r["bell_pairs"], 100_000)
        self.assertEqual(r["measurement_bits"], 200_000)
        self.assertEqual(r["magic_resources"], 20_000)
        self.assertEqual(r["quantum_memory_between_uses"], 0)


class TestReuse(unittest.TestCase):
    def test_exact_failure(self):
        self.assertEqual(reuse_failure(Fraction(1, 2), 3), Fraction(7, 8))
        self.assertAlmostEqual(
            float(reuse_failure(Fraction(1, 1000), 1000)), 0.6323, places=3)

    def test_union_bound(self):
        self.assertEqual(reuse_union_bound(Fraction(1, 1000), 100),
                         Fraction(1, 10))
        self.assertEqual(reuse_union_bound(Fraction(1, 2), 10), Fraction(1))

    def test_negligible_vs_poly(self):
        r = negligible_vs_poly(128, 3)
        self.assertEqual(r["uses"], 128 ** 3)
        self.assertEqual(r["log2_bound"], -107.0)
        self.assertLess(r["bound"], Fraction(1, 2 ** 100))


class TestOracle(unittest.TestCase):
    def test_oracle_census(self):
        c = oracle_census(10, 1, 100)
        self.assertEqual(c["description_bits"], 1024)
        self.assertEqual(c["revealed_bits_at_most"], 100)
        self.assertEqual(c["remaining_candidates"], 2 ** 924)

    def test_deutsch_jozsa(self):
        c = deutsch_jozsa_census(3)
        self.assertEqual((c["total_functions"], c["constant"],
                          c["balanced"]), (256, 2, 70))
        self.assertEqual(c["promise_fraction"], Fraction(9, 32))
        self.assertEqual(c["classical_worst_queries"], 5)
        self.assertEqual(c["quantum_queries"], 1)

    def test_walsh_and(self):
        self.assertEqual(walsh_probs([1, 1, 1, -1]),
                         [Fraction(1, 4)] * 4)

    def test_walsh_linear(self):
        probs = walsh_probs([1, -1, -1, 1])
        self.assertEqual(max(probs), Fraction(1))
        self.assertEqual(sum(probs), Fraction(1))

    def test_walsh_census_n2(self):
        self.assertEqual(walsh_census(2),
                         {Fraction(1): 8, Fraction(1, 4): 8})


class TestGaugeAndPrograms(unittest.TestCase):
    def test_dilation_gauge(self):
        self.assertEqual(dilation_gauge(4)["permutation_dilations"], 24)
        self.assertEqual(dilation_gauge(4)["guess_prob_permutation_gauge"],
                         Fraction(1, 24))
        self.assertEqual(dilation_gauge(1)["permutation_dilations"], 1)

    def test_program_census(self):
        self.assertEqual(program_census(1), [0, 1, 1, 0, 1, 0, 0, 1])
        counts = program_census(4)
        self.assertEqual(sum(counts), 256)
        self.assertEqual(counts[0], 32)   # identity channel
        self.assertEqual(counts[1], 40)   # T channel
        self.assertEqual(counts[2], 20)   # S channel

    def test_program_orbit_symmetry(self):
        counts = program_census(8)
        for k in range(8):
            self.assertEqual(counts[k], counts[(-k) % 8])


class TestOwFAndState(unittest.TestCase):
    def test_owf_guess(self):
        r = owf_guess(128, 2 ** 40)
        self.assertEqual(r["classical_log2"], -88.0)
        self.assertEqual(r["quantum_log2"], -48.0)
        self.assertEqual(r["quantum_proxy"], Fraction(1, 2 ** 48))

    def test_reusable_state_packing(self):
        self.assertEqual(reusable_state_packing(128, 7)["log2_guess_floor"],
                         -121)
        self.assertEqual(reusable_state_packing(128, 14)["log2_guess_floor"],
                         -114)
        self.assertEqual(reusable_state_packing(128, 128)["guess_floor_proxy"],
                         Fraction(1))


class TestPhaseError(unittest.TestCase):
    def test_pi(self):
        m = phase_error_metrics(math.pi)
        self.assertAlmostEqual(m["diamond_dist"], 1.0)
        self.assertAlmostEqual(m["avg_fidelity"], 1 / 3)

    def test_small_theta_ratio(self):
        m = phase_error_metrics(0.01)
        self.assertAlmostEqual(m["diamond_dist"], 0.005, places=5)
        self.assertGreater(m["ratio_diamond_over_infidelity"], 299)
        self.assertLess(m["ratio_diamond_over_infidelity"], 301)


if __name__ == "__main__":
    unittest.main()
