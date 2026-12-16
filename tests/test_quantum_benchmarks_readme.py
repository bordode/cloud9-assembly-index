"""Worked experiment for research/quantum-benchmarks/README.md.

What this computes
------------------
Reimplements, in the standard library only (no Qiskit, no network, no
sampling randomness), the core of
quantum_state_complexity_benchmark.py: the SHA-256 byte-to-Ry-angle
state preparation for seed "cloud9_baseline_v1" on 6 qubits, the exact
statevector of the closed-ring (0-1-2-3-4-5-0) plus cross-bridge
(0-3, 1-4, 2-5) CNOT circuit, the XY4/XY8/XY16/XY32 dynamical
decoupling pulse patterns and their idle-delay schedule inside the
480 ns window, and the script's metrics -- Shannon entropy H (bits),
distribution concentration (1 - H/N) * 100 %, and Jensen-Shannon
divergence (base 2) against a baseline.  It then checks the README /
cloud9_quantum_benchmarks_v1.1.json headline numbers for internal
consistency: the XY16 > XY8 > XY32 concentration ordering, the
Mermin-Svetlichny values against the classical (2.0), Svetlichny
hybrid (2.8284) and Tsirelson (4.0) bounds, and the LNN depth
reduction 64 -> 18.  Recorded values are read from the fetched JSON
copy under ../sources/quantum-benchmarks/ (repo-layout fallback
included).

What this does NOT show
-----------------------
Anything about the original 156-qubit hardware runs.  As the README's
own provenance note says, the script reproduces the simulated path,
not the recorded device values, and re-running it will not regenerate
them; the JSON numbers are checked here only for arithmetic/internal
consistency, not re-measured.  This test does not run Qiskit/Aer, does
not simulate the T1/T2 + depolarizing noise model, and so cannot
reproduce a noisy XY-sweep or a transpiled depth (e.g. XY16 depth
101 in the JSON).  It also does not validate the Mermin-Svetlichny
measurement itself (no correlator data is in the repo), the GHZ
subspace populations, or any Cloud-9 assembly-index interpretation of
entropy/concentration.  Note the exact noiseless result below: every
CNOT and every X/Y decoupling pulse is a permutation of computational
basis states (up to phase), so the noiseless output distribution is
just a relabelling of the Ry product distribution and its entropy is
fixed by the seed angles alone -- entanglement topology and decoupling
sequence cannot change H at all without noise.
"""

import hashlib
import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_SOURCE_DIRS = [
    _HERE.parent / "sources" / "quantum-benchmarks",
    _HERE.parent / "research" / "quantum-benchmarks",
    _HERE,
]
JSON_NAME = "cloud9_quantum_benchmarks_v1.1.json"
SCRIPT_NAME = "quantum_state_complexity_benchmark.py"
README_NAME = "README.md"

NUM_QUBITS = 6
SEED = "cloud9_baseline_v1"
IDLE_DELAY_NS = 480

# Pulse patterns transcribed verbatim from the script's
# build_ring_entangled_circuit.
PULSE_PATTERNS = {
    "NONE": [],
    "XY4": ["X", "Y", "X", "Y"],
    "XY8": ["X", "Y", "X", "Y", "Y", "X", "Y", "X"],
    "XY16": [
        "X", "Y", "X", "Y", "Y", "X", "Y", "X",
        "X", "Y", "X", "Y", "Y", "X", "Y", "X",
    ],
    "XY32": [
        "X", "Y", "X", "Y", "Y", "X", "Y", "X",
        "X", "Y", "X", "Y", "Y", "X", "Y", "X",
        "Y", "X", "Y", "X", "X", "Y", "X", "Y",
        "Y", "X", "Y", "X", "X", "Y", "X", "Y",
    ],
}


def load_source(name):
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        name + " not found in: " + ", ".join(str(d) for d in _SOURCE_DIRS)
    )


# --- Reimplementation of the script's core computation -----------------

def deterministic_seed_angles(seed_string, num_qubits):
    """Script's SHA-256 byte-to-Ry mapping (little-endian bytes)."""
    digest = hashlib.sha256(seed_string.encode("utf-8")).hexdigest()
    hash_int = int(digest, 16)
    return [
        (((hash_int >> (8 * i)) & 0xFF) / 256.0) * math.pi
        for i in range(num_qubits)
    ]


def apply_single_qubit(state, matrix, qubit, num_qubits):
    out = [0j] * len(state)
    for i in range(len(state)):
        bit = (i >> qubit) & 1
        i0 = i & ~(1 << qubit)
        i1 = i | (1 << qubit)
        out[i] = matrix[bit][0] * state[i0] + matrix[bit][1] * state[i1]
    return out


def apply_cnot(state, control, target):
    out = list(state)
    for i in range(len(state)):
        if (i >> control) & 1:
            out[i] = state[i ^ (1 << target)]
    return out


def ideal_probabilities(dd_sequence="NONE"):
    """Exact noiseless output distribution of the script's circuit.

    Qubit q is bit q of the basis index; any other labelling only
    permutes the probabilities and leaves every metric here unchanged.
    """
    n = NUM_QUBITS
    state = [0j] * (2 ** n)
    state[0] = 1.0 + 0j
    for q, theta in enumerate(deterministic_seed_angles(SEED, n)):
        c, s = math.cos(theta / 2), math.sin(theta / 2)
        state = apply_single_qubit(state, [[c, -s], [s, c]], q, n)
    for q in range(n):  # closed ring
        state = apply_cnot(state, q, (q + 1) % n)
    for q in range(n // 2):  # cross-diameter bridges
        state = apply_cnot(state, q, q + n // 2)
    x_gate = [[0, 1], [1, 0]]
    y_gate = [[0, -1j], [1j, 0]]
    for axis in PULSE_PATTERNS[dd_sequence]:
        for q in range(n):
            state = apply_single_qubit(
                state, x_gate if axis == "X" else y_gate, q, n
            )
    return [abs(a) ** 2 for a in state]


def shannon_entropy_bits(probs):
    return -sum(p * math.log2(p) for p in probs if p > 0)


def concentration_pct(entropy_bits, num_qubits=NUM_QUBITS):
    return (1.0 - entropy_bits / num_qubits) * 100.0


def jensen_shannon_divergence(p, q):
    """Base-2 JSD, as in the script (scipy jensenshannon(...) ** 2)."""
    def kl(a, b):
        return sum(x * math.log2(x / y) for x, y in zip(a, b) if x > 0)
    m = [(x + y) / 2 for x, y in zip(p, q)]
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def delay_schedule_ns(num_pulses, idle_delay_ns=IDLE_DELAY_NS):
    """The script's per-qubit delay gaps around the DD pulses."""
    if num_pulses == 0:
        return []
    dt = max(1, idle_delay_ns // num_pulses)
    gaps = [dt // 2]
    for idx in range(num_pulses):
        gaps.append(dt // 2 if idx == num_pulses - 1 else dt)
    return gaps


# Exact values from the reimplementation above.
EXPECTED_ANGLES = [
    0.4049709280, 1.2394564766, 0.1718058482,
    1.8653206381, 1.2026409377, 0.3067961576,
]
EXPECTED_IDEAL_H = 3.2319277688          # bits
EXPECTED_IDEAL_CONCENTRATION = 46.1345371871  # %, N = 6
EXPECTED_DOMINANT_PCT = 27.0408793245    # %


class TestQuantumBenchmarksReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(load_source(JSON_NAME))
        cls.script = load_source(SCRIPT_NAME)
        cls.readme = load_source(README_NAME)
        cls.empirical = cls.data["empirical_benchmarks"]
        cls.dd = cls.empirical["dynamical_decoupling_scaling"]
        cls.dd_results = {r["sequence"]: r for r in cls.dd["results"]}
        cls.ideal_probs = ideal_probabilities("NONE")

    # -- Script structure transcribed from the fetched source ----------

    def test_seed_angles_reproduce(self):
        angles = deterministic_seed_angles(SEED, NUM_QUBITS)
        self.assertEqual(len(angles), NUM_QUBITS)
        for got, expected in zip(angles, EXPECTED_ANGLES):
            self.assertAlmostEqual(got, expected, places=9)
            self.assertGreaterEqual(got, 0.0)
            self.assertLess(got, math.pi)  # byte/256 * pi, byte <= 255
        # Deterministic: same seed, same angles.
        self.assertEqual(angles, deterministic_seed_angles(SEED, NUM_QUBITS))

    def test_topology_matches_json(self):
        topology = self.dd["topology"]
        self.assertEqual(topology["qubits"], NUM_QUBITS)
        self.assertEqual(
            [tuple(e) for e in topology["ring_edges"]],
            [(q, (q + 1) % NUM_QUBITS) for q in range(NUM_QUBITS)],
        )
        self.assertEqual(
            [tuple(e) for e in topology["cross_edges"]],
            [(q, q + NUM_QUBITS // 2) for q in range(NUM_QUBITS // 2)],
        )

    def test_noise_model_parameters_match_readme_and_json(self):
        # Script defaults: T1 = 210 us, T2 = 220.34 us, as in the README;
        # 220.34 us is also the JSON rank-1 cluster mean T2.
        self.assertRegex(self.script, r"t1_us: float = 210\.0")
        self.assertRegex(self.script, r"t2_us: float = 220\.34")
        self.assertIn("220.34", self.readme)
        clusters = self.empirical["hardware_topology_calibration"][
            "high_stability_clusters"
        ]
        self.assertEqual(clusters[0]["mean_t2_us"], 220.34)
        self.assertEqual(
            self.data["hardware_substrate"]["total_qubits"], 156
        )
        # FLAG (script problem, not a README number): the delay noise is
        # built once as thermal_relaxation_error(t1_ns, t2_ns, 30.0) --
        # a fixed 30 ns duration for every delay instruction, whatever
        # its actual length (7-120 ns across the sweep).  Longer XY
        # sequences also insert more delay instructions, so each gets
        # another full 30 ns thermal-relaxation error.  The simulated
        # XY trade-off therefore partly measures instruction count, not
        # just idle dephasing vs gate error.  Assert the true source
        # text so a fix to duration-scaled errors trips this test.
        self.assertRegex(
            self.script,
            r"thermal_relaxation_error\(t1_ns, t2_ns, 30\.0\)",
        )

    def test_dd_patterns_and_delay_schedule(self):
        for name, pulses in PULSE_PATTERNS.items():
            expected_len = 0 if name == "NONE" else int(name[2:])
            self.assertEqual(len(pulses), expected_len, msg=name)
            self.assertTrue(set(pulses) <= {"X", "Y"}, msg=name)
        # XY8 is the XY4 pattern plus its reverse-order echo; XY16 is
        # XY8 twice -- as transcribed from the script.
        self.assertEqual(PULSE_PATTERNS["XY16"], PULSE_PATTERNS["XY8"] * 2)
        for name in ("XY4", "XY8", "XY16"):
            self.assertEqual(
                sum(delay_schedule_ns(len(PULSE_PATTERNS[name]))),
                IDLE_DELAY_NS,
                msg=name,
            )
        # FLAG (minor): XY32 does not fill the stated 480 ns window.
        # dt = 480 // 32 = 15 and the half-gaps truncate (15 // 2 = 7),
        # so the script's schedule totals 479 ns.  Assert the true
        # total, not 480.
        self.assertEqual(sum(delay_schedule_ns(32)), 479)

    # -- Exact noiseless worked experiment -----------------------------

    def test_metric_definitions_sanity(self):
        self.assertAlmostEqual(shannon_entropy_bits([0.5, 0.5]), 1.0)
        self.assertAlmostEqual(shannon_entropy_bits([1.0] + [0.0] * 63), 0.0)
        self.assertAlmostEqual(
            shannon_entropy_bits([1 / 64] * 64), 6.0
        )
        self.assertAlmostEqual(concentration_pct(0.0), 100.0)
        self.assertAlmostEqual(concentration_pct(6.0), 0.0)
        p = [0.25, 0.75]
        self.assertAlmostEqual(jensen_shannon_divergence(p, p), 0.0)
        self.assertAlmostEqual(
            jensen_shannon_divergence([1.0, 0.0], [0.0, 1.0]), 1.0
        )

    def test_ideal_state_entropy_and_concentration(self):
        probs = self.ideal_probs
        self.assertEqual(len(probs), 64)
        self.assertAlmostEqual(sum(probs), 1.0, places=12)
        h = shannon_entropy_bits(probs)
        self.assertAlmostEqual(h, EXPECTED_IDEAL_H, places=9)
        self.assertAlmostEqual(
            concentration_pct(h), EXPECTED_IDEAL_CONCENTRATION, places=7
        )
        self.assertAlmostEqual(
            max(probs) * 100, EXPECTED_DOMINANT_PCT, places=7
        )
        # Cross-check: CNOTs only permute basis states, so H must equal
        # the sum of the single-qubit binary entropies of the Ry
        # preparations.
        angles = deterministic_seed_angles(SEED, NUM_QUBITS)
        h_product = 0.0
        for theta in angles:
            p1 = math.sin(theta / 2) ** 2
            h_product += shannon_entropy_bits([1 - p1, p1])
        self.assertAlmostEqual(h, h_product, places=12)

    def test_dd_sequences_do_not_change_noiseless_distribution(self):
        # Each XY sequence is +/- identity per qubit (up to phase) and
        # X/Y pulses permute basis states, so noiseless H, concentration
        # and JSD-vs-ideal are identical for every sequence.  Any XY
        # ordering in the results is purely a noise effect.
        ideal_sorted = sorted(self.ideal_probs)
        for name in PULSE_PATTERNS:
            probs = ideal_probabilities(name)
            for got, expected in zip(sorted(probs), ideal_sorted):
                self.assertAlmostEqual(got, expected, places=12, msg=name)
            self.assertAlmostEqual(
                shannon_entropy_bits(probs), EXPECTED_IDEAL_H,
                places=9, msg=name,
            )
            self.assertAlmostEqual(
                jensen_shannon_divergence(probs, self.ideal_probs),
                0.0, places=12, msg=name,
            )

    def test_finite_shot_counts_stay_near_exact(self):
        # Deterministic largest-remainder rounding of the exact
        # distribution to the script's 8192 shots (in place of Aer
        # sampling): the counts -> probs -> metrics path must land
        # within shot noise of the exact values, with tiny JSD.
        shots = 8192
        raw = [p * shots for p in self.ideal_probs]
        counts = [math.floor(x) for x in raw]
        remainder = shots - sum(counts)
        order = sorted(
            range(len(raw)), key=lambda i: raw[i] - counts[i], reverse=True
        )
        for i in order[:remainder]:
            counts[i] += 1
        self.assertEqual(sum(counts), shots)
        sampled = [c / shots for c in counts]
        self.assertAlmostEqual(
            shannon_entropy_bits(sampled), EXPECTED_IDEAL_H, delta=0.01
        )
        self.assertLess(
            jensen_shannon_divergence(sampled, self.ideal_probs), 0.001
        )

    # -- Recorded JSON / README headline consistency -------------------

    def test_dd_headline_ordering_and_range(self):
        xy8 = self.dd_results["XY8"]["distribution_concentration_pct"]
        xy16 = self.dd_results["XY16"]["distribution_concentration_pct"]
        xy32 = self.dd_results["XY32"]["distribution_concentration_pct"]
        self.assertEqual((xy8, xy16, xy32), (50.0513, 50.2976, 49.0123))
        # README headline: XY16 peak, then XY8, then XY32.
        self.assertGreater(xy16, xy8)
        self.assertGreater(xy8, xy32)
        peak = self.dd_results["XY16"]["peak_run_concentration_pct"]
        self.assertEqual(peak, 50.3549)
        # README range 50.30%-50.35% is the rounded mean-to-peak span.
        self.assertEqual(round(xy16, 2), 50.30)
        self.assertEqual(round(peak, 2), 50.35)
        self.assertEqual(round(xy8, 2), 50.05)
        self.assertEqual(round(xy32, 2), 49.01)
        for name, result in self.dd_results.items():
            self.assertEqual(result["pulses"], int(name[2:]))

    def test_xy16_entropy_concentration_discrepancy(self):
        # FLAG (does not reproduce): the README/JSON pair XY16
        # concentration 50.2976% with H = 1.4541 bits, but under the
        # stated definition (1 - H/N) * 100 with N = 6, H = 1.4541
        # gives 75.765%, and 50.2976% implies H = 2.9821 bits.  No
        # integer N reconciles the pair (N = 3 gives 51.53%).  Assert
        # the true arithmetic, not the headline pairing.
        h_recorded = self.dd_results["XY16"]["shannon_entropy_bits"]
        conc_recorded = self.dd_results["XY16"][
            "distribution_concentration_pct"
        ]
        self.assertEqual(h_recorded, 1.4541)
        self.assertAlmostEqual(concentration_pct(h_recorded), 75.765, places=9)
        implied_h = NUM_QUBITS * (1 - conc_recorded / 100.0)
        self.assertAlmostEqual(implied_h, 2.982144, places=9)
        self.assertGreater(abs(concentration_pct(h_recorded) - conc_recorded), 25)

    def test_noiseless_baseline_discrepancy(self):
        # FLAG (does not reproduce): the JSON's noiseless concentration
        # baseline is 76.04% (implying H = 1.4376 bits at N = 6, close
        # to the recorded XY16 H above), but the script's exact
        # noiseless circuit gives H = 3.2319 bits / 46.13% (see
        # test_ideal_state_entropy_and_concentration).  Per the README
        # provenance note the recorded values came from hardware runs
        # the script does not regenerate; still, as a statement about
        # this circuit/seed the 76.04% baseline does not reproduce.
        divergence = self.dd["ideal_vs_noisy_divergence"]
        self.assertEqual(divergence["noiseless_concentration_baseline_pct"], 76.04)
        self.assertEqual(divergence["jensen_shannon_divergence"], 0.1546)
        implied_h = NUM_QUBITS * (1 - 76.04 / 100.0)
        self.assertAlmostEqual(implied_h, 1.4376, places=9)
        self.assertGreater(EXPECTED_IDEAL_H - implied_h, 1.7)
        self.assertGreater(76.04 - EXPECTED_IDEAL_CONCENTRATION, 29)

    def test_mermin_svetlichny_headline(self):
        mermin = self.empirical["tripartite_non_locality_mermin_svetlichny"]
        self.assertEqual(mermin["classical_lhv_bound"], 2.0)
        self.assertEqual(mermin["quantum_tsirelson_bound"], 4.0)
        # Svetlichny hybrid bound 2.8284 is 2*sqrt(2) rounded.
        self.assertAlmostEqual(
            mermin["svetlichny_hybrid_bound"], 2 * math.sqrt(2), places=4
        )
        raw = mermin["measured_raw_M"]
        mitigated = mermin["mitigated_M"]
        self.assertEqual((raw, mitigated), (3.6738, 3.7795))
        # Both exceed classical and hybrid bounds, even at -1 sigma,
        # and stay below the Tsirelson bound.
        for value, std in (
            (raw, mermin["measured_raw_M_std"]),
            (mitigated, mermin["mitigated_M_std"]),
        ):
            self.assertGreater(value - std, mermin["svetlichny_hybrid_bound"])
            self.assertLess(value + std, mermin["quantum_tsirelson_bound"])
        self.assertGreater(mitigated, raw)
        # README: mitigated is 94.5% of the Tsirelson bound
        # (3.7795 / 4 = 94.4875%, which rounds to 94.5%).
        self.assertAlmostEqual(mitigated / 4.0 * 100, 94.4875, places=9)
        self.assertEqual(round(mitigated / 4.0 * 100, 1), 94.5)
        self.assertEqual(mermin["tsirelson_saturation_pct"], 94.5)
        # GHZ populations are recorded-only (no data to recompute);
        # check only that they are sane percentages, mitigated > raw.
        self.assertLess(
            mermin["ghz_subspace_population_raw_pct"],
            mermin["ghz_subspace_population_mitigated_pct"],
        )
        self.assertLess(mermin["ghz_subspace_population_mitigated_pct"], 100)

    def test_lnn_routing_depth_and_multiplier(self):
        lnn = self.empirical["hardware_topology_calibration"][
            "lnn_routing_optimization"
        ]
        self.assertEqual(lnn["unoptimized_depth"], 64)
        self.assertEqual(lnn["lnn_refactored_depth"], 18)
        self.assertLess(lnn["lnn_refactored_depth"], lnn["unoptimized_depth"])
        # FLAG (does not reproduce as a depth ratio): README/JSON quote
        # a 3.40x stability gain/multiplier, but 64 / 18 = 3.5556.
        # If 3.40x is a separately measured stability figure it is not
        # derivable from the two depths given.  Assert the true ratio.
        self.assertEqual(lnn["stability_multiplier"], 3.4)
        self.assertAlmostEqual(64 / 18, 3.5555555556, places=9)
        self.assertGreater(abs(64 / 18 - 3.4), 0.15)


if __name__ == "__main__":
    unittest.main()
