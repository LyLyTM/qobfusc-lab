"""Print the 10 census tables behind the README findings.

Run: python3 -m benchmarks.bench
"""

import math
from fractions import Fraction

from qobfusc.core import (
    EXAMPLE_MATRICES,
    correction_census,
    deutsch_jozsa_census,
    dilation_gauge,
    distinct_query_unitaries,
    negligible_vs_poly,
    oracle_census,
    owf_guess,
    phase_error_metrics,
    phase_orbit_census,
    program_census,
    reusable_state_packing,
    reuse_failure,
    teleport_resources,
    walsh_census,
)


def table(title):
    print(f"\n== {title} ==")


def main():
    table("1. Phase-gate orbits under inverse/conjugate queries")
    for n in (4, 8, 16, 64, 256):
        c = phase_orbit_census(n)
        print(f"N={n:4d} orbits={c['orbits']:4d} fixed={c['fixed']} "
              f"pairs={c['pairs']:4d} guess={c['guess_prob']} "
              f"remaining_bits={c['remaining_bits']} "
              f"leaked={c['leaked_bits']:.4f}")

    table("2. Distinct unitaries from the four query types")
    for name, m in EXAMPLE_MATRICES.items():
        print(f"{name:16s} distinct={distinct_query_unitaries(m)}")

    table("3. Gate-teleportation correction: Pauli or not")
    for n in (8, 16, 64):
        c = correction_census(n)
        print(f"N={n:3d} Pauli corrections={c['pauli_count']} "
              f"non-Pauli={c['non_pauli_count']} k={c['pauli_k']}")
    r = teleport_resources(gates=100, non_clifford=20, uses=1000)
    print(f"100 gates (20 non-Clifford) x 1000 uses: "
          f"Bell pairs={r['bell_pairs']} meas bits={r['measurement_bits']} "
          f"magic={r['magic_resources']} "
          f"quantum memory between uses={r['quantum_memory_between_uses']}")

    table("4. Reuse error accumulation")
    eps, uses = Fraction(1, 1000), 1000
    print(f"eps={float(eps):.0e} uses={uses} "
          f"failure exact={float(reuse_failure(eps, uses)):.4f}")
    # Large case in float: the exact Fraction has ~10^6-digit parts.
    eps_f, uses = 1e-6, 10 ** 6
    print(f"eps={eps_f:.0e} uses={uses} "
          f"failure approx={-math.expm1(uses * math.log1p(-eps_f)):.4f}")
    for lam, deg in [(40, 3), (80, 3), (128, 3), (128, 5)]:
        r = negligible_vs_poly(lam, deg)
        print(f"lambda={lam} uses=lambda^{deg}={r['uses']} "
              f"log2 union bound={r['log2_bound']:.1f}")

    table("5. Classical oracle budget f:{0,1}^n->{0,1}")
    for n, q in [(10, 100), (20, 1000), (30, 10 ** 6)]:
        c = oracle_census(n, 1, q)
        print(f"n={n} description={c['description_bits']} bits "
              f"q={q} revealed<={c['revealed_bits_at_most']} bits "
              f"remaining candidates=2^{c['description_bits'] - q}")

    table("6. Deutsch-Jozsa promise census + Walsh max-prob census (n=2)")
    for n in (1, 2, 3, 4):
        c = deutsch_jozsa_census(n)
        print(f"n={n} total={c['total_functions']} constant={c['constant']} "
              f"balanced={c['balanced']} promise={c['promise_fraction']} "
              f"classical worst={c['classical_worst_queries']} "
              f"quantum={c['quantum_queries']}")
    print("Walsh max-prob distribution n=2:", walsh_census(2))

    table("7. Stinespring gauge (permutation subgroup)")
    for rank in range(1, 7):
        g = dilation_gauge(rank)
        print(f"rank={rank} dilations>={g['permutation_dilations']:4d} "
              f"guess={g['guess_prob_permutation_gauge']} "
              f"entropy>={g['gauge_entropy_bits_at_least']:.3f} bits")

    table("8. Same-channel program census (alphabet T,Tdag,S,Z mod 8)")
    for length in (1, 2, 4, 8):
        counts = program_census(length)
        print(f"L={length} counts={counts} total={sum(counts)}")

    table("9. OWF guessing + reusable-state packing (lambda=128)")
    r = owf_guess(128, 2 ** 40)
    print(f"q=2^40 classical log2={r['classical_log2']:.0f} "
          f"quantum proxy log2={r['quantum_log2']:.0f}")
    for s in (7, 14, 28, 64, 128):
        p = reusable_state_packing(128, s)
        print(f"s={s:3d} qubits orthogonal=2^{s} "
              f"log2 guess floor proxy={p['log2_guess_floor']}")

    table("10. Phase error: diamond (entangled) vs average infidelity")
    for theta in (math.pi, math.pi / 2, math.pi / 4, 0.1, 0.01):
        m = phase_error_metrics(theta)
        print(f"theta={theta:.4f} diamond={m['diamond_dist']:.6f} "
              f"avg_infidelity={m['avg_infidelity']:.3e} "
              f"ratio={m['ratio_diamond_over_infidelity']:.1f}")


if __name__ == "__main__":
    main()
