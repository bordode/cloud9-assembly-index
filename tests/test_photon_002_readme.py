"""Worked experiment for docs/research/README_C9-2026-PHOTON-002.md.

What this computes
------------------
Checks the README's actual quantitative claims for internal consistency
against its structured entry
(C9-2026-PHOTON-002_room_temperature_polariton_supersolid.json), read
from the fetched copy under ../sources/photon-002/ (repo-layout
fallback included): the 21-author / 7-institution counts, journal
volume/issue/article/DOI and the paper -> press -> date-added
intervals, the five confidence percentages (90/90/90/85/70), the key
numbers (two degenerate minima, two MeLPPP layers, ~60 C ceiling,
"a few picoseconds", "a few hours"), layer 1 and clusters 1/4/5, and
the BIO-006 comparison-table numbers (71 THz from an 87 THz mode,
~2.2 um cristae) with their derived period/wavelength arithmetic.

It also reimplements, in the standard library only (complex matrices
and statevectors by hand; no NumPy, no Qiskit, no network, no
sampling randomness), the cores of the two scripts paired with this
README by the audit:

* cosmic_quantum_network_test.py -- superdense coding on a Werner-like
  Bell mixture rho = v|Phi+><Phi+| + (1-v)I/4 under single-qubit
  depolarizing noise of strength lambda, versus sending two unentangled
  qubits through the same channel.  Exact confusion matrices, success
  probability, bit-error rate and mutual information are computed from
  the density matrices and checked against the closed forms the script
  asserts: dense success 1 - 3*lambda/4, baseline success
  (1 - lambda/2)**2, BER lambda/2 for BOTH schemes, visibility success
  (1 + 3*v*(1-lambda))/4, uniform endpoints, and Bob's reduced state
  I/2 for every encoding (no signalling).
* ghz_phase_calibration_analogue.py -- the 3-qubit GHZ phase probe
  (H on q1, CX 1->0, CX 1->2, phase gates totalling pi/2, toy rz phase
  error delta on q0, compensation rz(-compensation), H on all qubits).
  The exact odd-parity fraction is (1 + sin(delta - compensation))/2,
  so the baseline is exactly 1/2, the uncorrected injected 0.20 rad
  gives 0.59933..., and an exact-probability scan over the script's
  41 candidates (-0.40..0.40 in steps of 0.02) selects compensation
  0.20 uniquely.  The recorded ghz_probe_2026-04-07.json distribution
  is also checked arithmetically.

What this does NOT show
-----------------------
Anything about the polariton supersolid itself.  The README is a
literature note about a peer-reviewed paper (Muszyński et al.,
Science Advances 12(42), eaee4875); no stripe period, condensate
density, voltage, or lifetime measurement is in the repo, so none of
the physics numbers can be recomputed here -- they are checked only
for README<->JSON consistency and unit arithmetic.  The confidence
percentages are the curator's judgement, not measured quantities.
"A few picoseconds" and "a few hours" are press-reported orders of
magnitude (the JSON itself notes they are not in the paper's
abstract), so they cannot be pinned to a value.  Neither script
mentions polaritons, supersolids, or PHOTON-002, and the README's
Files section lists neither script: the pairing is the audit's, and
no README claim is computed by either script (see FLAGs below).  The
dense-coding and GHZ results are ideal-model arithmetic; they say
nothing about any hardware, and the GHZ probe JSON is, by its own
caveat, not a fidelity measurement.
"""

import cmath
import json
import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_SOURCE_DIRS = [
    _HERE.parent / "sources" / "photon-002",
    _HERE.parent / "docs" / "research",
    _HERE,
]
README_NAME = "README_C9-2026-PHOTON-002.md"
JSON_NAME = "C9-2026-PHOTON-002_room_temperature_polariton_supersolid.json"
COSMIC_NAME = "cosmic_quantum_network_test.py"
GHZ_NAME = "ghz_phase_calibration_analogue.py"
PROBE_NAME = "ghz_probe_2026-04-07.json"
DUPLICATE_NAME = "room-temperature-polariton-supersolid.md"


def load_source(name):
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        name + " not found in: " + ", ".join(str(d) for d in _SOURCE_DIRS)
    )


def source_path(name):
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            return path
    return None


# --- Small complex-matrix helpers (stdlib reimplementation) -----------

def kron(a, b):
    return [
        [a[i // len(b)][j // len(b[0])] * b[i % len(b)][j % len(b[0])]
         for j in range(len(a[0]) * len(b[0]))]
        for i in range(len(a) * len(b))
    ]


def matmul(a, b):
    return [
        [sum(a[i][k] * b[k][j] for k in range(len(b)))
         for j in range(len(b[0]))]
        for i in range(len(a))
    ]


def dagger(a):
    return [[a[j][i].conjugate() for j in range(len(a))]
            for i in range(len(a[0]))]


def evolve(rho, u):
    return matmul(matmul(u, rho), dagger(u))


def outer(ket):
    return [[x * y.conjugate() for y in ket] for x in ket]


I2 = [[1, 0], [0, 1]]
X = [[0, 1], [1, 0]]
Y = [[0, -1j], [1j, 0]]
Z = [[1, 0], [0, -1]]
_SQRT2 = math.sqrt(2.0)
H_GATE = [[1 / _SQRT2, 1 / _SQRT2], [1 / _SQRT2, -1 / _SQRT2]]
CNOT = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
DECODE = matmul(kron(H_GATE, I2), CNOT)  # script: kron(H, I) @ CNOT
PHI_PLUS = [1 / _SQRT2, 0, 0, 1 / _SQRT2]
BELL = outer(PHI_PLUS)


def depolarize(rho, lam, operators):
    """Script's channel: (1-3lam/4) rho + (lam/4) sum_P P rho P-dagger."""
    n = len(rho)
    out = [[(1 - 3 * lam / 4) * rho[i][j] for j in range(n)]
           for i in range(n)]
    for op in operators:
        rotated = evolve(rho, op)
        for i in range(n):
            for j in range(n):
                out[i][j] += (lam / 4) * rotated[i][j]
    return out


def measure_probs(rho):
    probs = [min(1.0, max(0.0, rho[i][i].real)) for i in range(len(rho))]
    total = sum(probs)
    return [p / total for p in probs]


def dense_confusion(lam, visibility=1.0):
    shared = [[visibility * BELL[i][j]
               + (1 - visibility) * (0.25 if i == j else 0.0)
               for j in range(4)] for i in range(4)]
    rows = []
    for a in (0, 1):
        for b in (0, 1):
            encode = kron(matmul(Z if a else I2, X if b else I2), I2)
            transmitted = depolarize(
                evolve(shared, encode), lam,
                [kron(p, I2) for p in (X, Y, Z)])
            rows.append(measure_probs(evolve(transmitted, DECODE)))
    return rows


def baseline_confusion(lam):
    rows = []
    for a in (0, 1):
        for b in (0, 1):
            singles = []
            for bit in (a, b):
                ket = [1, 0] if bit == 0 else [0, 1]
                singles.append(measure_probs(
                    depolarize(outer(ket), lam, [X, Y, Z])))
            rows.append([singles[0][i] * singles[1][j]
                         for i in range(2) for j in range(2)])
    return rows


def metrics(confusion):
    """Script's metrics: success, BER (Hamming/2), MI in bits (uniform in)."""
    success = sum(confusion[i][i] for i in range(4)) / 4
    ber = sum(confusion[i][j] * bin(i ^ j).count("1")
              for i in range(4) for j in range(4)) / 4 / 2
    py = [sum(confusion[i][j] for i in range(4)) / 4 for j in range(4)]
    mi = 0.0
    for i in range(4):
        for j in range(4):
            joint = confusion[i][j] / 4
            if joint > 0:
                mi += joint * math.log2(joint / (0.25 * py[j]))
    return success, ber, mi


def wilson(successes, n):
    z = 1.959963984540054
    p = successes / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, center - half), min(1.0, center + half)


# --- GHZ statevector reimplementation ----------------------------------
# Qubit q is bit q of the basis index (little-endian, as in Qiskit).

def apply_1q(state, matrix, qubit):
    out = [0j] * len(state)
    for i in range(len(state)):
        bit = (i >> qubit) & 1
        i0 = i & ~(1 << qubit)
        i1 = i | (1 << qubit)
        out[i] = matrix[bit][0] * state[i0] + matrix[bit][1] * state[i1]
    return out


def apply_cx(state, control, target):
    out = list(state)
    for i in range(len(state)):
        if (i >> control) & 1:
            out[i] = state[i ^ (1 << target)]
    return out


def phase_gate(theta):
    return [[1, 0], [0, cmath.exp(1j * theta)]]


def rz_gate(phi):
    return [[cmath.exp(-1j * phi / 2), 0],
            [0, cmath.exp(1j * phi / 2)]]


def ghz_probe_state(delta=0.0, compensation=0.0, measure_basis=True):
    """Script's phase_probe circuit, as an exact statevector."""
    state = [1 + 0j] + [0j] * 7
    state = apply_1q(state, H_GATE, 1)
    state = apply_cx(state, 1, 0)
    state = apply_cx(state, 1, 2)
    theta = math.pi / 8
    state = apply_1q(state, phase_gate(theta), 0)
    state = apply_1q(state, phase_gate(2 * theta), 1)
    state = apply_1q(state, phase_gate(theta), 2)
    state = apply_1q(state, rz_gate(delta), 0)
    state = apply_1q(state, rz_gate(-compensation), 0)
    if measure_basis:
        for q in range(3):
            state = apply_1q(state, H_GATE, q)
    return state


def odd_parity_exact(delta=0.0, compensation=0.0):
    state = ghz_probe_state(delta, compensation)
    return sum(abs(amp) ** 2 for i, amp in enumerate(state)
               if bin(i).count("1") % 2 == 1)


def odd_parity_fraction(counts):
    """Script's helper, verbatim logic."""
    shots = sum(counts.values())
    odd = sum(count for bitstring, count in counts.items()
              if bitstring.replace(" ", "").count("1") % 2 == 1)
    return odd / shots


class TestReadmeJsonConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_NAME)
        cls.entry = json.loads(load_source(JSON_NAME))

    def test_author_and_institution_counts(self):
        authors = self.entry["source"]["authors"]
        self.assertEqual(len(authors), 21)
        self.assertEqual(self.entry["key_numbers"]["author_count"], 21)
        self.assertIn("the 21 authors listed above", self.readme)
        for name in authors:
            self.assertIn(name.split()[-1], self.readme)
        self.assertEqual(len(self.entry["source"]["institutions"]), 7)
        line = next(l for l in self.readme.splitlines()
                    if l.startswith("Institutions:"))
        self.assertEqual(line.count(";") + 1, 7)

    def test_citation_and_dates(self):
        src = self.entry["source"]
        self.assertEqual((src["journal"], src["volume"], src["issue"],
                          src["article_number"]),
                         ("Science Advances", 12, 42, "eaee4875"))
        self.assertIn("*Science Advances* 12(42), eaee4875, "
                      "16 October 2026", self.readme)
        self.assertIn("10.1126/sciadv.aee4875", self.readme)
        self.assertEqual(src["doi"], "10.1126/sciadv.aee4875")
        published = date.fromisoformat(src["published"])
        press = date.fromisoformat(self.entry["press_coverage"]["published"])
        added = date.fromisoformat(self.entry["date_added"])
        self.assertEqual((press - published).days, 21)
        # README: press 6 November 2026, date added 2026-11-06 -- same day.
        self.assertEqual(press, added)
        self.assertIn("6 November 2026", self.readme)
        self.assertIn("**Date added:** 2026-11-06", self.readme)

    def test_confidence_table_matches_json(self):
        readme_pcts = [int(m) for m in
                       re.findall(r"\| (\d+)% \|", self.readme)]
        json_pcts = [round(c["confidence"] * 100)
                     for c in self.entry["claims"]]
        self.assertEqual(readme_pcts, [90, 90, 90, 85, 70])
        self.assertEqual(readme_pcts, json_pcts)
        # FLAG: these are curator judgements, not reproducible quantities;
        # only their README<->JSON agreement is testable.  The press-only
        # claim is (correctly) the least confident.
        self.assertEqual(min(readme_pcts), 70)
        self.assertEqual(self.entry["claims"][-1]["source"], "press")

    def test_key_numbers(self):
        key = self.entry["key_numbers"]
        self.assertEqual(key["degenerate_condensate_minima"], 2)
        self.assertIn("two degenerate minima", self.readme)
        self.assertIn("two layers of the organic polymer MeLPPP",
                      self.readme)
        self.assertEqual(key["microcavity_max_operating_temperature_C"], 60)
        self.assertIn("approaching 60°C", self.readme)
        self.assertIn("up to ~60 °C", self.readme)
        # 60 C = 333.15 K; "room temperature" itself is never given a
        # number in either file, so no tighter check is possible.
        self.assertAlmostEqual(60 + 273.15, 333.15)
        self.assertEqual(key["polariton_lifetime"], "a few picoseconds")
        self.assertIn("**a few picoseconds**", self.readme)
        self.assertIn("degrade within hours", self.readme)
        self.assertIn("usable for only a few hours", self.readme)
        # FLAG: "a few picoseconds" / "a few hours" / 60 C / tunability
        # are press-reported (JSON press note: "not in the paper's
        # abstract"); the README limitations say the same.  Vague by
        # construction -- asserted here only as transcribed, not verified.
        self.assertIn("not in the paper's abstract",
                      self.entry["press_coverage"]["note"])

    def test_layer_clusters_and_status(self):
        self.assertEqual(self.entry["layer_assignment"], 1)
        self.assertIn("**Layer assignment:** 1", self.readme)
        self.assertEqual(self.entry["clusters"], [1, 4, 5])
        for cluster in (1, 4, 5):
            self.assertIn("**Cluster %d," % cluster, self.readme)
        self.assertTrue(self.entry["status"]["peer_reviewed"])
        self.assertFalse(self.entry["status"]["independently_replicated"])
        self.assertIn("not yet independently replicated", self.readme)
        self.assertIsNone(self.entry["audit_score"])
        self.assertIn("not yet assigned", self.readme)

    def test_bio006_table_arithmetic(self):
        # Comparison-table numbers as printed; derived quantities only.
        self.assertIn("71 THz level, from the 87 THz", self.readme)
        self.assertIn("~2.2 µm", self.readme)
        self.assertAlmostEqual(71 / 87, 0.816092, places=6)
        c = 299792458.0
        wavelength_um = c / 71e12 * 1e6
        self.assertAlmostEqual(wavelength_um, 4.222429, places=6)
        self.assertAlmostEqual(1 / 71e12 * 1e15, 14.084507, places=6)
        # Half the 71 THz vacuum wavelength is 2.11 um, within ~4% of the
        # table's ~2.2 um cristae length.  The README does not state this
        # relation; it is arithmetic context, not a verified claim, and
        # the README itself warns PHOTON-002 shows nothing about cells.
        self.assertAlmostEqual(wavelength_um / 2, 2.111214, places=6)
        self.assertLess(abs(2.2 - wavelength_um / 2) / 2.2, 0.05)
        self.assertIn("does not show that condensates", self.readme)

    def test_scripts_not_referenced_by_readme(self):
        # FLAG (pairing): neither audit-paired script is mentioned in the
        # README, its Files section lists only the JSON and itself, and
        # neither script mentions the supersolid.  Asserted as the true
        # state of the fetched files, not silently "fixed".
        self.assertNotIn("cosmic_quantum_network_test", self.readme)
        self.assertNotIn("ghz_phase_calibration_analogue", self.readme)
        files_section = self.readme.split("## Files")[1].split("---")[0]
        self.assertEqual(files_section.count("`"), 4)  # two filenames
        for name in (COSMIC_NAME, GHZ_NAME):
            script = load_source(name).lower()
            self.assertNotIn("polariton", script)
            self.assertNotIn("supersolid", script)
            self.assertNotIn("photon-002", script)

    def test_duplicate_readme_copy(self):
        path = source_path(DUPLICATE_NAME)
        if path is None:
            self.skipTest("duplicate copy not in fetched sources")
        # FLAG: docs/research/ also holds room-temperature-polariton-
        # supersolid.md, byte-identical to the README (both 8528 bytes
        # in the directory listing) and not listed in Files.
        self.assertEqual(path.read_text(encoding="utf-8-sig"), self.readme)


class TestCosmicDenseCoding(unittest.TestCase):
    NOISE_VALUES = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]

    def test_script_constants_transcribed(self):
        script = load_source(COSMIC_NAME)
        self.assertIn("SEED = 20261020", script)
        self.assertIn("SHOTS_PER_MESSAGE = 20_000", script)
        self.assertIn("[0.0, 0.1, 0.25, 0.5, 0.75, 1.0]", script)
        self.assertIn("BELL_VISIBILITY = 1.0", script)
        # FLAG (script hygiene): top-level code -- importing the file
        # runs 12 x 80,000 sampled shots, writes CSV/JSON/PNG into
        # quantum_network_results/, and needs NumPy + Matplotlib.
        # Nothing here imports or runs it; the core is reimplemented.
        self.assertIn('out_dir = Path(\'quantum_network_results\')', script)
        self.assertIn("import numpy as np", script)

    def test_ideal_decoding_is_identity(self):
        for confusion in (dense_confusion(0.0), baseline_confusion(0.0)):
            for i in range(4):
                for j in range(4):
                    self.assertAlmostEqual(confusion[i][j],
                                           1.0 if i == j else 0.0,
                                           places=12)

    def test_confusion_matrix_structure(self):
        for lam in self.NOISE_VALUES:
            dense = dense_confusion(lam)
            for i in range(4):
                self.assertAlmostEqual(sum(dense[i]), 1.0, places=12)
                for j in range(4):
                    expected = 1 - 3 * lam / 4 if i == j else lam / 4
                    self.assertAlmostEqual(dense[i][j], expected, places=12)
            base = baseline_confusion(lam)
            for i in range(4):
                self.assertAlmostEqual(sum(base[i]), 1.0, places=12)
                for j in range(4):
                    flips = bin(i ^ j).count("1")
                    expected = (lam / 2) ** flips * (1 - lam / 2) ** (2 - flips)
                    self.assertAlmostEqual(base[i][j], expected, places=12)

    def test_success_and_ber_closed_forms(self):
        # The script's own asserted formulas, verified from the matrices
        # on a finer grid than its noise values.
        for step in range(21):
            lam = step / 20
            d_success, d_ber, _ = metrics(dense_confusion(lam))
            b_success, b_ber, _ = metrics(baseline_confusion(lam))
            self.assertAlmostEqual(d_success, 1 - 3 * lam / 4, places=12)
            self.assertAlmostEqual(b_success, (1 - lam / 2) ** 2, places=12)
            self.assertAlmostEqual(d_ber, lam / 2, places=12)
            self.assertAlmostEqual(b_ber, lam / 2, places=12)
            # Dense coding wins on whole-message success for 0<lam<1
            # (gap lam(1-lam)/4) but NOT on bit-error rate: BERs coincide.
            self.assertAlmostEqual(d_success - b_success,
                                   lam * (1 - lam) / 4, places=12)

    def test_headline_table_values(self):
        # (lambda, dense success, baseline success, BER) at script grid.
        expected = [
            (0.0, 1.0, 1.0, 0.0),
            (0.1, 0.925, 0.9025, 0.05),
            (0.25, 0.8125, 0.765625, 0.125),
            (0.5, 0.625, 0.5625, 0.25),
            (0.75, 0.4375, 0.390625, 0.375),
            (1.0, 0.25, 0.25, 0.5),
        ]
        for lam, d_exp, b_exp, ber_exp in expected:
            self.assertAlmostEqual(metrics(dense_confusion(lam))[0],
                                   d_exp, places=12)
            self.assertAlmostEqual(metrics(baseline_confusion(lam))[0],
                                   b_exp, places=12)
            self.assertAlmostEqual(metrics(dense_confusion(lam))[1],
                                   ber_exp, places=12)

    def test_mutual_information_closed_forms(self):
        for lam in self.NOISE_VALUES:
            _, _, mi_dense = metrics(dense_confusion(lam))
            _, _, mi_base = metrics(baseline_confusion(lam))
            p, q = 1 - 3 * lam / 4, lam / 4
            expected_dense = 2.0
            if p > 0:
                expected_dense += p * math.log2(p)
            if q > 0:
                expected_dense += 3 * q * math.log2(q)
            e = lam / 2
            h2 = 0.0 if e in (0.0, 1.0) else (
                -e * math.log2(e) - (1 - e) * math.log2(1 - e))
            self.assertAlmostEqual(mi_dense, expected_dense, places=12)
            self.assertAlmostEqual(mi_base, 2 * (1 - h2), places=12)
        # Spot values: at lambda=0.5, dense MI 0.4512 bits in 1 channel
        # use vs baseline 0.3774 bits in 2 uses (0.1887/use).  The
        # per-use advantage excludes entanglement distribution/memory
        # costs -- the script states this; it is accounting, not physics.
        self.assertAlmostEqual(metrics(dense_confusion(0.5))[2],
                               0.4512050593, places=9)
        self.assertAlmostEqual(metrics(baseline_confusion(0.5))[2],
                               0.3774437511, places=9)
        self.assertAlmostEqual(metrics(dense_confusion(0.0))[2], 2.0,
                               places=12)
        self.assertAlmostEqual(metrics(dense_confusion(1.0))[2], 0.0,
                               places=12)

    def test_visibility_curve_and_endpoints(self):
        for step in range(21):
            lam = step / 20
            success = metrics(dense_confusion(lam, visibility=0.6))[0]
            self.assertAlmostEqual(success, (1 + 3 * 0.6 * (1 - lam)) / 4,
                                   places=12)
        for confusion in (dense_confusion(1.0), baseline_confusion(1.0),
                          dense_confusion(0.0, visibility=0.0)):
            for row in confusion:
                for prob in row:
                    self.assertAlmostEqual(prob, 0.25, places=12)
        # Werner-state eigenvalues: v + (1-v)/4 once, (1-v)/4 thrice;
        # trace 1, positive -- a valid density matrix for 0<=v<=1.
        for v in (0.0, 0.6, 1.0):
            eigs = [v + (1 - v) / 4] + [(1 - v) / 4] * 3
            self.assertAlmostEqual(sum(eigs), 1.0, places=12)
            self.assertGreaterEqual(min(eigs), 0.0)

    def test_no_signalling_bob_marginal(self):
        for a in (0, 1):
            for b in (0, 1):
                encode = kron(matmul(Z if a else I2, X if b else I2), I2)
                encoded = evolve(BELL, encode)
                # Trace out Alice (first qubit): Bob's 2x2 reduced state.
                bob = [[encoded[2 * i][2 * j] + encoded[2 * i + 1][2 * j + 1]
                        for j in range(2)] for i in range(2)]
                for i in range(2):
                    for j in range(2):
                        self.assertAlmostEqual(
                            bob[i][j], 0.5 if i == j else 0.0, places=12)

    def test_wilson_interval_values(self):
        # n = 4 messages x 20,000 shots, as in the script's records.
        low, high = wilson(80000, 80000)
        self.assertAlmostEqual(low, 0.9999519841, places=9)
        self.assertEqual(high, 1.0)
        low, high = wilson(20000, 80000)
        self.assertAlmostEqual(low, 0.2470114822, places=9)
        self.assertAlmostEqual(high, 0.2530125258, places=9)
        self.assertLess(low, 0.25)
        self.assertGreater(high, 0.25)


class TestGhzPhaseAnalogue(unittest.TestCase):
    def test_script_constants_transcribed(self):
        script = load_source(GHZ_NAME)
        self.assertIn("shots = 4096", script)
        self.assertIn("injected_phase = 0.20", script)
        self.assertIn("np.linspace(-0.40, 0.40, 41)", script)
        self.assertIn("theta = np.pi / 8", script)
        # FLAG (script hygiene): needs qiskit + qiskit-aer (not stdlib),
        # and contains no assertions -- it prints sampled fractions and
        # leaves correctness to the reader.  The exact values below are
        # what its printed numbers estimate.
        self.assertIn("from qiskit import QuantumCircuit", script)
        self.assertNotIn("assert", script)

    def test_ghz_state_and_total_phase(self):
        state = ghz_probe_state(measure_basis=False)
        self.assertAlmostEqual(sum(abs(a) ** 2 for a in state), 1.0,
                               places=12)
        # Only |000> and |111> populated, equal weight; relative phase
        # pi/8 + 2*(pi/8) + pi/8 = pi/2 (script comment), as designed.
        for i, amp in enumerate(state):
            if i not in (0, 7):
                self.assertAlmostEqual(abs(amp), 0.0, places=12)
        self.assertAlmostEqual(abs(state[0]), 1 / _SQRT2, places=12)
        self.assertAlmostEqual(abs(state[7]), 1 / _SQRT2, places=12)
        relative = state[7] / state[0]
        self.assertAlmostEqual(relative.real, 0.0, places=12)
        self.assertAlmostEqual(relative.imag, 1.0, places=12)  # e^{i pi/2}

    def test_odd_parity_closed_form(self):
        for delta in (-0.4, -0.2, 0.0, 0.2, 0.4):
            for comp in (-0.4, -0.1, 0.0, 0.2, 0.4):
                self.assertAlmostEqual(
                    odd_parity_exact(delta, comp),
                    (1 + math.sin(delta - comp)) / 2, places=12)
        # Headline settings: baseline exactly 1/2 (maximally sensitive
        # operating point), uncorrected 0.20 rad -> 0.59933...,
        # compensation 0.20 restores 1/2 exactly.
        self.assertAlmostEqual(odd_parity_exact(0.0, 0.0), 0.5, places=12)
        self.assertAlmostEqual(odd_parity_exact(0.20, 0.0),
                               0.5993346654, places=9)
        self.assertAlmostEqual(odd_parity_exact(0.20, 0.20), 0.5, places=12)
        # Sensitivity at baseline: dP/d(delta) = cos(0)/2 = 0.5 per rad.
        eps = 1e-6
        slope = (odd_parity_exact(eps) - odd_parity_exact(-eps)) / (2 * eps)
        self.assertAlmostEqual(slope, 0.5, places=6)

    def test_exact_scan_selects_injected_phase(self):
        candidates = [-0.40 + 0.02 * i for i in range(41)]
        self.assertEqual(len(candidates), 41)
        scored = sorted(
            (abs(odd_parity_exact(0.20, c) - 0.5), round(c, 2))
            for c in candidates)
        self.assertAlmostEqual(scored[0][0], 0.0, places=12)
        self.assertEqual(scored[0][1], 0.20)
        # Neighbours 0.18/0.22 sit ~0.0100 away in parity fraction --
        # barely above the 4096-shot sampling noise (SE ~0.0078), so the
        # script's sampled scan can land a step or two off 0.20.
        self.assertAlmostEqual(scored[1][0], 0.0099993333, places=9)
        self.assertAlmostEqual(math.sqrt(0.25 / 4096), 0.0078125, places=12)
        # FLAG (script design): the scan matches the *sampled* baseline
        # fraction (seed 100) rather than the known exact 0.5, and each
        # candidate uses a different seed, so selection noise compounds.
        # Exact-probability matching (above) is the reproducible core.
        script = load_source(GHZ_NAME)
        self.assertIn("abs(fraction - baseline)", script)
        self.assertIn("seed=200 + index", script)

    def test_odd_parity_fraction_helper(self):
        counts = {"000": 10, "011": 10, "101": 10, "110": 10}
        self.assertEqual(odd_parity_fraction(counts), 0.0)
        counts = {"001": 3, "010": 1, "000": 4}
        self.assertEqual(odd_parity_fraction(counts), 0.5)
        # Space-separated register format is handled by the helper.
        self.assertEqual(odd_parity_fraction({"0 01": 1, "0 00": 1}), 0.5)


class TestGhzProbeRecord(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.probe = json.loads(load_source(PROBE_NAME))

    def test_distribution_arithmetic(self):
        dist = self.probe["distribution_low3bits"]
        self.assertEqual(sorted(dist),
                         ["000", "001", "010", "011",
                          "100", "101", "110", "111"])
        # FLAG (rounding): printed probabilities sum to 1.0001, not 1.
        self.assertAlmostEqual(sum(dist.values()), 1.0001, places=9)
        self.assertAlmostEqual(dist["000"] + dist["111"], 0.7543, places=9)
        self.assertEqual(self.probe["ghz_population_000_plus_111"], 0.7543)
        self.assertGreater(self.probe["ghz_population_000_plus_111"], 0.5)
        odd = sum(p for bits, p in dist.items() if bits.count("1") % 2)
        self.assertAlmostEqual(odd, 0.4627, places=9)
        self.assertIn("not a fidelity measurement", self.probe["caveat"])

    def test_implied_denominator_is_1152_not_shots(self):
        # FLAG (non-reproducing record): "shots" says 1024, but every
        # printed probability is an integer count over 1152 (the
        # counts_note's "1152 byte-records"), not over 1024.  Asserted
        # as the true arithmetic; the record is not silently corrected.
        dist = self.probe["distribution_low3bits"]
        self.assertEqual(self.probe["shots"], 1024)
        counts = {bits: round(p * 1152) for bits, p in dist.items()}
        self.assertEqual(sum(counts.values()), 1152)
        for bits, p in dist.items():
            self.assertAlmostEqual(counts[bits] / 1152, p, places=4)
            self.assertNotAlmostEqual(p * 1024, round(p * 1024), places=3)
        self.assertEqual(counts["000"] + counts["111"], 476 + 393)
        self.assertAlmostEqual((476 + 393) / 1152, 0.7543402778, places=9)
        odd_counts = sum(n for bits, n in counts.items()
                         if bits.count("1") % 2)
        self.assertEqual(odd_counts, 533)
        self.assertAlmostEqual(odd_counts / 1152, 0.4626736111, places=9)

    def test_gate_counts(self):
        gates = self.probe["gates"]
        self.assertEqual(gates, {"rz": 10, "sx": 7, "cz": 2, "measure": 3})
        self.assertEqual(sum(gates.values()), 22)
        self.assertEqual(self.probe["qubits_used"], 3)
        self.assertEqual(self.probe["depth"], 10)
        self.assertLessEqual(self.probe["depth"], sum(gates.values()))


if __name__ == "__main__":
    unittest.main()
