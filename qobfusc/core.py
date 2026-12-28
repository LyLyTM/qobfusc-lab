"""Exact toy formalisations around classical obfuscation of quantum channels.

Inspired by the abstract of arXiv:2612.41419 (Atul Mantri, submitted
24 Dec 2026): a reusable, non-interactive classical obfuscator for all
polynomial-size quantum circuits in the classical oracle model, assuming
post-quantum one-way functions; evaluation teleports every gate (including
non-Clifford) through Bell pairs prepared by querying hidden classical
functions; security is simulation-based relative to an ideal functionality
answering forward, inverse and complex-conjugate queries to a random
Stinespring dilation; such queries are inherent to classical programs; a
reusable quantum state of superlogarithmic size is necessary and sufficient
to remove conjugate queries in the oracle model; in the plain model even
conjugate queries do not save simulation-based security for an explicit
one-qubit phase-gate family, and correct plain-model iO for that family
implies post-quantum one-way functions.

This module does NOT reproduce the construction or any proof.  It formalises
the combinatorics the abstract points at, exactly with Fraction and full
enumeration wherever possible: phase-gate orbits under inverse/conjugate
queries, the Klein-four query group, gate-teleportation corrections leaving
the Pauli group, reuse error accumulation, classical-oracle query budgets,
Deutsch-Jozsa / Walsh census, Stinespring gauge counting, same-channel
program census, one-way-function guessing bounds, and diamond-vs-average
error for phase channels.  Pure standard library.
"""

from fractions import Fraction
from itertools import product
import math


# --------------------------------------------------------------------------
# 1. Phase-gate family under forward / inverse / conjugate queries.
#    P(k) = diag(1, exp(2*pi*i*k/N)).  Inverse and complex conjugate both
#    send k -> -k (mod N); transpose is the identity on a diagonal gate.
# --------------------------------------------------------------------------

def phase_orbit(k, n):
    """Orbit of phase exponent k under k -> -k (mod n)."""
    return frozenset({k % n, (-k) % n})


def phase_orbit_census(n):
    """Census of the N phase gates under inverse/conjugate queries.

    Returns dict with orbit counts and the exact probability that an
    adversary who sees only the orbit (what the ideal functionality leaks
    for this family) guesses the exact gate, for uniform k.
    """
    orbits = {phase_orbit(k, n) for k in range(n)}
    fixed = sum(1 for o in orbits if len(o) == 1)
    pairs = sum(1 for o in orbits if len(o) == 2)
    # Guess one element of the observed orbit: success 1/|orbit| given the
    # orbit, and each orbit is hit with probability |orbit|/N, so the
    # unconditional success probability is (#orbits)/N exactly.
    guess = Fraction(len(orbits), n)
    # Remaining entropy: only pair-orbits leave 1 bit, hit with prob.
    # (N - fixed)/N when N even (fixed = 2: k=0 and k=N/2).
    remaining_bits = Fraction(n - fixed, n)
    return {
        "n": n,
        "orbits": len(orbits),
        "fixed": fixed,
        "pairs": pairs,
        "guess_prob": guess,
        "remaining_bits": remaining_bits,
        "leaked_bits": math.log2(n) - float(remaining_bits),
    }


def phase_dist_sq(delta_k, n):
    """Squared trace distance between P(k)|+> and P(k+delta)|+>.

    Equals sin^2(pi*delta/N).  Returned as an exact Fraction when the value
    is rational (delta/N in {0, 1/6, 1/4, 1/3, 1/2} up to symmetry), else a
    float.
    """
    d = delta_k % n
    d = min(d, n - d)
    # sin^2(pi * d/n) rational cases via cos(2*pi*d/n) rational:
    # cos values 1, 1/2, 0, -1/2, -1 give sin^2 = (1-cos)/2.
    frac = Fraction(d, n)
    rational = {
        Fraction(0): Fraction(0),
        Fraction(1, 6): Fraction(1, 4),
        Fraction(1, 4): Fraction(1, 2),
        Fraction(1, 3): Fraction(3, 4),
        Fraction(1, 2): Fraction(1),
    }
    if frac in rational:
        return rational[frac]
    return math.sin(math.pi * d / n) ** 2


# --------------------------------------------------------------------------
# 2. The four query types form a Klein four-group; on special families
#    they collapse.  Represent a 2x2 matrix with exact Fraction complex
#    entries as ((a, b), (c, d)) with each entry a (re, im) Fraction pair.
# --------------------------------------------------------------------------

def _conj_entry(e):
    return (e[0], -e[1])


def mat_dagger(m):
    return ((_conj_entry(m[0][0]), _conj_entry(m[1][0])),
            (_conj_entry(m[0][1]), _conj_entry(m[1][1])))


def mat_conj(m):
    return tuple(tuple(_conj_entry(e) for e in row) for row in m)


def mat_transpose(m):
    return ((m[0][0], m[1][0]), (m[0][1], m[1][1]))


QUERY_OPS = {
    "forward": lambda m: m,
    "inverse": mat_dagger,      # for unitary U, inverse = dagger
    "conjugate": mat_conj,
    "transpose": mat_transpose,  # = conjugate of inverse
}


def distinct_query_unitaries(m):
    """How many distinct unitaries the four query types give for matrix m."""
    return len({op(m) for op in QUERY_OPS.values()})


def query_group_table():
    """Composition table of {forward, inverse, conjugate, transpose}.

    Each op is (flip_conj, flip_transpose) over GF(2)^2; composition is XOR,
    i.e. the Klein four-group V4: every non-identity op is its own inverse
    and the product of any two distinct non-identity ops is the third.
    """
    ops = {"forward": (0, 0), "conjugate": (1, 0),
           "transpose": (0, 1), "inverse": (1, 1)}
    inv = {v: k for k, v in ops.items()}
    table = {}
    for a, va in ops.items():
        for b, vb in ops.items():
            table[(a, b)] = inv[(va[0] ^ vb[0], va[1] ^ vb[1])]
    return table


def _c(re, im=0):
    return (Fraction(re), Fraction(im))


# Named exact examples (unnormalised where noted; distinctness is
# scale-invariant for the collapse pattern).
EXAMPLE_MATRICES = {
    # S gate diag(1, i): inverse == conjugate, transpose == forward -> 2
    "S_gate": ((_c(1), _c(0)), (_c(0), _c(0, 1))),
    # Hadamard (unnormalised, real symmetric): all four coincide -> 1
    "Hadamard": ((_c(1), _c(1)), (_c(1), _c(-1))),
    # Real rotation 3-4-5: conjugate == forward, inverse == transpose -> 2
    "real_rotation": ((_c(Fraction(3, 5)), _c(Fraction(-4, 5))),
                      (_c(Fraction(4, 5)), _c(Fraction(3, 5)))),
    # Generic complex shear (not unitary; pattern only): all distinct -> 4
    "generic_complex": ((_c(1), _c(0, 1)), (_c(2), _c(1, 1))),
}


# --------------------------------------------------------------------------
# 3. Gate teleportation corrections.  Teleporting a diagonal gate
#    D(theta) = diag(1, e^{i theta}) through a Bell pair leaves, for the
#    X-type measurement outcome, the correction D X D^dagger =
#    cos(theta) X + sin(theta) Y.  This is a Pauli (up to phase) iff
#    theta is a multiple of pi/2 -- i.e. Clifford diagonal gates teleport
#    with Pauli corrections, the T gate (theta = pi/4) does not.
# --------------------------------------------------------------------------

def correction_is_pauli(k, n=8):
    """theta = 2*pi*k/n; correction cos*X + sin*Y is Pauli iff one
    coefficient vanishes, i.e. theta a multiple of pi/2."""
    return (4 * k) % n == 0


def correction_census(n=8):
    pauli = [k for k in range(n) if correction_is_pauli(k, n)]
    return {"n": n, "pauli_k": pauli, "pauli_count": len(pauli),
            "non_pauli_count": n - len(pauli)}


def teleport_resources(gates, non_clifford, uses):
    """Resource census for evaluating an obfuscated circuit `uses` times.

    Per evaluation: one Bell pair and two measurement bits per gate,
    one magic-state-like resource per non-Clifford gate, and zero quantum
    memory carried between uses (the program is classical and reusable).
    """
    return {
        "bell_pairs": gates * uses,
        "measurement_bits": 2 * gates * uses,
        "magic_resources": non_clifford * uses,
        "quantum_memory_between_uses": 0,
        "outcome_patterns_per_use": 4 ** gates,
    }


# --------------------------------------------------------------------------
# 4. Reuse: exponentially small per-use error vs polynomially many uses.
# --------------------------------------------------------------------------

def reuse_failure(eps, uses):
    """Exact failure probability 1 - (1-eps)^uses for independent uses."""
    return 1 - (1 - eps) ** uses


def reuse_union_bound(eps, uses):
    return min(Fraction(1), uses * eps)


def negligible_vs_poly(lam, degree):
    """eps = 2^-lam per use, uses = lam^degree: union bound as a Fraction
    and as log2 of the bound (negative = still negligible)."""
    uses = lam ** degree
    bound = Fraction(uses, 2 ** lam)
    return {"uses": uses, "bound": bound,
            "log2_bound": degree * math.log2(lam) - lam}


# --------------------------------------------------------------------------
# 5. Classical oracle budget: hidden functions f: {0,1}^n -> {0,1}^m.
# --------------------------------------------------------------------------

def oracle_census(n, m, queries):
    """Description size and what q classical queries can reveal."""
    inputs = 2 ** n
    # Guard: 2^(m*2^n) is astronomically large as an integer for n >= 30;
    # only materialise it when the description is small.
    total_functions = 2 ** (m * inputs) if m * inputs <= 10000 else None
    revealed_bits = queries * m
    remaining_bits = m * (inputs - queries) if queries <= inputs else 0
    remaining = 2 ** remaining_bits if remaining_bits <= 10000 else None
    return {
        "inputs": inputs,
        "description_bits": m * inputs,
        "total_functions": total_functions,
        "revealed_bits_at_most": revealed_bits,
        "remaining_candidates": remaining,
        "remaining_bits": remaining_bits,
        "guess_prob": Fraction(1, remaining) if remaining else None,
    }


def deutsch_jozsa_census(n):
    """Constant vs balanced promise: counts and query costs."""
    inputs = 2 ** n
    total = 2 ** inputs
    constant = 2
    balanced = math.comb(inputs, inputs // 2)
    return {
        "n": n,
        "total_functions": total,
        "constant": constant,
        "balanced": balanced,
        "promise_fraction": Fraction(constant + balanced, total),
        "classical_worst_queries": inputs // 2 + 1,
        "quantum_queries": 1,
    }


def walsh_probs(signs):
    """Exact output probabilities of one phase-kickback query: the squared
    Walsh-Hadamard transform of the sign vector (+1/-1 per input)."""
    n = len(signs)
    k = int(math.log2(n))
    assert 2 ** k == n
    probs = []
    for a in range(n):
        s = sum(signs[x] * (-1) ** (bin(a & x).count("1") % 2)
                for x in range(n))
        probs.append(Fraction(s * s, n * n))
    return probs


def walsh_census(n):
    """Over all 2^(2^n) sign functions: distribution of max output prob."""
    inputs = 2 ** n
    dist = {}
    for bits in product([1, -1], repeat=inputs):
        mx = max(walsh_probs(list(bits)))
        dist[mx] = dist.get(mx, 0) + 1
    return dist


# --------------------------------------------------------------------------
# 6. Stinespring dilation gauge: a channel of Kraus rank r has dilations
#    related by unitaries on the r-dimensional environment.  The finite
#    permutation subgroup already gives r! distinct dilations of the same
#    channel; forward queries see only the channel.
# --------------------------------------------------------------------------

def dilation_gauge(rank):
    return {
        "rank": rank,
        "permutation_dilations": math.factorial(rank),
        "guess_prob_permutation_gauge": Fraction(1, math.factorial(rank)),
        "gauge_entropy_bits_at_least": math.log2(math.factorial(rank)),
    }


# --------------------------------------------------------------------------
# 7. Same channel, many programs: sequences over phase-gate exponents
#    {T=+1, T^dagger=-1, S=+2, Z=+4} (mod 8) implementing each channel.
#    iO must hide which sequence; the ideal functionality reveals only
#    the channel orbit {k, -k}.
# --------------------------------------------------------------------------

def program_census(length, alphabet=(1, -1, 2, 4), modulus=8):
    counts = [0] * modulus
    counts[0] = 1
    for _ in range(length):
        nxt = [0] * modulus
        for k in range(modulus):
            for a in alphabet:
                nxt[(k + a) % modulus] += counts[k]
        counts = nxt
    return counts


# --------------------------------------------------------------------------
# 8. One-way-function guessing: lambda-bit secret, q queries.
#    Classical success q/2^lambda; Grover-style quadratic speedup proxy
#    q^2/2^lambda (capped at 1).  Exact Fractions.
# --------------------------------------------------------------------------

def owf_guess(lam, queries):
    classical = Fraction(queries, 2 ** lam)
    quantum = min(Fraction(1), Fraction(queries * queries, 2 ** lam))
    return {"classical": classical, "quantum_proxy": quantum,
            "classical_log2": math.log2(queries) - lam,
            "quantum_log2": 2 * math.log2(queries) - lam}


def reusable_state_packing(lam, state_qubits):
    """Toy packing bound: a reusable s-qubit state has 2^s orthogonal
    states; against a lambda-bit secret the guessing floor proxy is
    2^(s-lambda) once s < lambda, and 1 (no hiding) once s >= lambda in
    this crude model.  Illustrates why 'superlogarithmic' (s >> log lam)
    is a different regime from s = O(log lam) and from s = lambda."""
    if state_qubits >= lam:
        floor = Fraction(1)
    else:
        floor = Fraction(1, 2 ** (lam - state_qubits))
    return {"orthogonal_states": 2 ** state_qubits,
            "guess_floor_proxy": floor,
            "log2_guess_floor": min(0, state_qubits - lam)}


# --------------------------------------------------------------------------
# 9. Error on entangled inputs: phase error P(theta) vs identity.
#    Diamond distance (half diamond norm) = |sin(theta/2)|, linear in
#    theta; average gate infidelity = (1 - cos theta)/3, quadratic.
#    "Exponentially small error even on entangled inputs" is the strong
#    (diamond) statement.
# --------------------------------------------------------------------------

def phase_error_metrics(theta):
    diamond = abs(math.sin(theta / 2))
    avg_fidelity = (2 * math.cos(theta / 2) ** 2 + 1) / 3
    return {"diamond_dist": diamond,
            "avg_fidelity": avg_fidelity,
            "avg_infidelity": 1 - avg_fidelity,
            "ratio_diamond_over_infidelity":
                diamond / (1 - avg_fidelity) if theta else float("inf")}
