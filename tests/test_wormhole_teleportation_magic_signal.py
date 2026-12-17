"""Worked experiment for docs/wormhole-teleportation-magic-signal.md.

What this computes
------------------
From the inputs stated in the note (system sizes N = 8, 10, 12
Majorana fermions; a roughly 40,000x fidelity-variance ratio at
equal average fidelity for 8 qubits; four protocol stages):
(1) the Hilbert-space arithmetic of those sizes -- N Majorana
fermions are N/2 qubits per side, so per-side dimensions
16/32/64 and left+right totals of 8/10/12 qubits, dimensions
256/1024/4096; (2) a one-qubit stabilizer Renyi entropy (magic)
toy -- stabilizer states have M2 = 0, Clifford rotations (axis
permutations) preserve M2 exactly, and a T-type rotation creates
M2 = 0.415, i.e. a magic-free Clifford scrambler cannot create
magic and amount alone is a single scalar; (3) a matched-decoding
toy for "necessary but not sufficient / structured
redistribution": with a fixed total resource, alignment with the
decoder gives signal 1 and orthogonality gives 0 at identical
resource amount, while zero resource gives 0 at any alignment;
(4) the mean/variance arithmetic behind the 40,000x claim -- an
explicit pair of fidelity distributions with identical means and
variance ratio exactly 40,000 (standard-deviation ratio 200),
plus the bound that fidelities in [0, 1] cap the smaller variance
at 6.25e-6.  Framing guards check the lane/limits on the face of
the note (preprint, not peer-reviewed, abstract + press summary
only, interpretive reading marked, sources present).  Note
resolves repo-layout first (docs/<note> beside tests/), then the
sandbox sources/ fallback.  Stdlib only, deterministic, no
network.

What this does NOT show
-----------------------
Anything about the actual SYK model, wormhole-inspired
teleportation, or the Joshi & Mishra preprint's numerics: no SYK
Hamiltonian is diagonalised, no teleportation fidelity is
simulated, and the note states no absolute fidelity, magic, or
variance values to reproduce.  The toys illustrate the logic of
the claims (magic as a Clifford invariant, amount vs alignment,
mean vs variance), not their truth in the model.  No assembly
index is measured.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 THE 40,000x VARIANCE RATIO CANNOT BE RECOMPUTED FROM
    THE NOTE: no absolute mean fidelity or either variance is
    stated, and the figure is attributed to the ScienceAlert
    reporting, not to the preprint abstract summarised above it.
    Only its arithmetic consequences check out (sd ratio 200;
    smaller variance <= 6.25e-6).  Likewise "fidelity improving
    as the system grows" and the transient magic "dip" at the
    fidelity peak carry no numbers at all.
  * FLAG 2 N = 8 MAJORANA vs "8 QUBITS" IS UNRECONCILED ON THE
    FACE OF THE NOTE: 8 Majorana fermions are 4 qubits on one
    side; "8 qubits" matches the smallest size only if it counts
    left+right together (4 + 4), which the note never says.  Read
    per-side, 8 qubits would be N = 16 Majorana, outside the
    studied 8/10/12.
  * FLAG 3 "ESTABLISHED" HEADING vs STATED EVIDENCE: the finding
    section is headed "(established)" while the note itself says
    preprint, not yet peer-reviewed, abstract + press summary
    only, full preprint unchecked.  The caveats are present and
    honest; the heading overstates them.  Related tension, noted
    in the note itself: a Clifford scrambler "fails equally" yet
    achieves "the same average teleportation fidelity" as
    Haar-random scrambling -- both sentences stand unreconciled
    except by the variance distinction.
  * FLAG 4 INTERPRETIVE OVERREACH MARKED AS SUCH: "perfectly
    legible" / "fastest scramblers in nature" appear only in the
    interpretive Cloud-9 section; no fidelity of 1 is claimed in
    the finding section.  Asserted as present-but-interpretive.
Clean: the three sizes, four stages, equal-mean/40,000x-variance
arithmetic, and all provenance caveats reproduce as stated.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "wormhole-teleportation-magic-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _magic_m2(bloch):
    """One-qubit stabilizer Renyi entropy M2 (magic).

    M2 = -log2( (1/4) * sum_P <P>^4 ) - log2(d), d = 2, over
    P in {I, X, Y, Z}; <I> = 1 and <X,Y,Z> are the Bloch vector.
    Stabilizer states give exactly 0.
    """
    s = 1.0 + sum(x ** 4 for x in bloch)
    return -math.log2(s / 4.0) - 1.0


def _mean(xs):
    return sum(xs) / len(xs)


def _var(xs):
    m = _mean(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


class WormholeTeleportationNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"N = (\d+), (\d+), (\d+) Majorana", cls.text)
        assert m, "stated system sizes not found"
        cls.sizes = tuple(int(x) for x in m.groups())
        m = re.search(r"roughly ([\d,]+)× larger variance in "
                      r"fidelity for (\d+) qubits", cls.text)
        assert m, "stated variance ratio not found"
        cls.var_ratio = int(m.group(1).replace(",", ""))
        cls.var_qubits = int(m.group(2))

    # --- framing guards: lane, limits, sources --------------------
    def test_note_has_required_sections(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources"):
            self.assertIn(section, self.text, section)

    def test_note_states_limits_on_its_face(self):
        for phrase in ("not yet peer-reviewed",
                       "the full preprint must be checked before "
                       "citing",
                       "The Cloud-9 reading is interpretive and "
                       "marked as such",
                       "The work is theoretical",
                       "honest tension",
                       "press framing"):
            self.assertIn(phrase, self.text, phrase)

    def test_sources_present(self):
        for phrase in ("Joshi & Mishra",
                       "Quantum magic is necessary but not "
                       "sufficient for wormhole-inspired "
                       "teleportation",
                       "arXiv preprint (IIT BHU)",
                       "Michelle Starr", "ScienceAlert",
                       "Oct 13, 2026",
                       "Sudhanva Joshi and Sunil Kumar Mishra",
                       "IIT Banaras Hindu University"):
            self.assertIn(phrase, self.text, phrase)

    def test_protocol_stages_and_models_named(self):
        for phrase in ("scrambling", "message insertion",
                       "left-right coupling", "extraction",
                       "Sachdev-Ye-Kitaev (SYK)",
                       "stabilizer Rényi entropy",
                       "double-trace coupling",
                       "chaotic random two-local model",
                       "magic-free Clifford scrambler",
                       "Haar-random"):
            self.assertIn(phrase, self.text, phrase)

    # --- worked experiment: system-size arithmetic ----------------
    def test_system_sizes_and_hilbert_dimensions(self):
        self.assertEqual(self.sizes, (8, 10, 12))
        self.assertIn("three system sizes studied", self.text)
        self.assertEqual(len(self.sizes), 3)
        # N Majorana fermions = N/2 qubits per side; WITP couples
        # a left and a right copy, so totals are N qubits.
        per_side_qubits = tuple(n // 2 for n in self.sizes)
        self.assertEqual(per_side_qubits, (4, 5, 6))
        self.assertEqual(tuple(2 ** q for q in per_side_qubits),
                         (16, 32, 64))          # per-side dims
        self.assertEqual(tuple(2 ** n for n in self.sizes),
                         (256, 1024, 4096))     # left+right dims
        # Each step up multiplies the total dimension by 4.
        dims = [2 ** n for n in self.sizes]
        self.assertEqual([b // a for a, b in zip(dims, dims[1:])],
                         [4, 4])

    def test_flag2_eight_qubits_mapping_unstated(self):
        # FLAG: the note never reconciles "N = 8 Majorana" with
        # "8 qubits".  Per side, 8 Majorana = 4 qubits; 8 qubits
        # per side would be N = 16, outside the studied range.
        # The figures agree only under a left+right total count
        # (4 + 4 = 8), which the note does not state.
        self.assertEqual(self.var_qubits, 8)
        self.assertEqual(self.sizes[0] // 2, 4)
        self.assertNotEqual(self.sizes[0] // 2, self.var_qubits)
        self.assertEqual(2 * (self.sizes[0] // 2), self.var_qubits)
        self.assertNotIn(2 * self.var_qubits, self.sizes)  # N=16
        self.assertNotIn("left+right", self.text)
        self.assertNotIn("per side", self.text)

    # --- worked experiment: magic toy ------------------------------
    def test_magic_zero_for_stabilizer_and_clifford_invariant(self):
        # Stabilizer states (Bloch vector on an axis): M2 = 0.
        for r in ((0, 0, 1), (1, 0, 0), (0, -1, 0)):
            self.assertAlmostEqual(_magic_m2(r), 0.0, places=12)
        # Clifford unitaries permute/flip Bloch axes; M2 depends
        # only on fourth powers, so it is exactly invariant -- a
        # magic-free Clifford scrambler stays magic-free, however
        # efficiently it mixes.  Check all signed permutations of
        # a generic magic state.
        r = (0.6, 0.48, 0.64)   # unit vector: .36+.2304+.4096 = 1
        self.assertAlmostEqual(sum(x * x for x in r), 1.0,
                               places=12)
        base = _magic_m2(r)
        self.assertGreater(base, 0.0)
        import itertools
        for perm in itertools.permutations(r):
            for signs in itertools.product((1, -1), repeat=3):
                p = tuple(s * x for s, x in zip(signs, perm))
                self.assertAlmostEqual(_magic_m2(p), base,
                                       places=12)

    def test_magic_created_by_nonclifford_rotation(self):
        # T-type rotation of |+> by pi/4 about z: Bloch vector
        # (cos pi/4, sin pi/4, 0), M2 = 0.4150...  Magic must be
        # injected by a non-Clifford resource; amount is a scalar
        # that says nothing about where it sits.
        r = (math.cos(math.pi / 4), math.sin(math.pi / 4), 0.0)
        self.assertAlmostEqual(_magic_m2(r), 0.4150374993,
                               places=9)
        # Maximal one-qubit magic (body diagonal) is larger still.
        d = 1.0 / math.sqrt(3.0)
        self.assertAlmostEqual(_magic_m2((d, d, d)),
                               0.5849625007, places=9)
        self.assertGreater(_magic_m2((d, d, d)), _magic_m2(r))
        self.assertIn("near-maximal magic *fails* to teleport",
                      self.text)
        self.assertIn("not the *amount* of non-stabilizerness",
                      self.text)

    # --- worked experiment: necessary but not sufficient ----------
    def test_amount_vs_alignment_toy(self):
        # Toy signal: squared overlap of a resource distribution
        # with a fixed decoder direction.  Same total resource
        # (unit norm), three fates.
        decoder = (1.0, 0.0, 0.0)

        def signal(resource):
            dot = sum(a * b for a, b in zip(resource, decoder))
            return dot * dot

        aligned = (1.0, 0.0, 0.0)          # structured, matched
        spread = tuple(1.0 / math.sqrt(3.0) for _ in range(3))
        orthogonal = (0.0, 1.0, 0.0)       # same amount, wrong place
        for v in (aligned, spread, orthogonal):
            self.assertAlmostEqual(sum(x * x for x in v), 1.0,
                                   places=12)   # identical amount
        self.assertAlmostEqual(signal(aligned), 1.0, places=12)
        self.assertAlmostEqual(signal(spread), 1.0 / 3.0,
                               places=12)
        self.assertAlmostEqual(signal(orthogonal), 0.0, places=12)
        # Necessary: zero resource signals nothing at any alignment.
        self.assertEqual(signal((0.0, 0.0, 0.0)), 0.0)
        # Not sufficient: doubling a misaligned resource still
        # signals nothing; a smaller aligned one beats it.
        self.assertEqual(signal((0.0, 2.0, 0.0)), 0.0)
        self.assertGreater(signal((0.5, 0.0, 0.0)),
                           signal((0.0, 2.0, 0.0)))
        self.assertIn("structured redistribution", self.text)
        self.assertIn("the decoding must be matched to the "
                      "scrambling", self.text)

    # --- worked experiment: mean vs variance ----------------------
    def test_equal_mean_variance_ratio_40000_arithmetic(self):
        self.assertEqual(self.var_ratio, 40000)
        # Explicit distributions: identical mean 0.5, spreads
        # differing by sqrt(40000) = 200 in standard deviation.
        mu, sigma = 0.5, 0.001
        tight = [mu - sigma, mu + sigma]
        wide = [mu - 200 * sigma, mu + 200 * sigma]
        self.assertAlmostEqual(_mean(tight), _mean(wide),
                               places=15)
        self.assertAlmostEqual(_var(wide) / _var(tight), 40000.0,
                               places=9)
        self.assertAlmostEqual(
            math.sqrt(_var(wide) / _var(tight)), 200.0, places=12)
        # Both stay inside the physical fidelity range [0, 1].
        self.assertTrue(all(0.0 <= x <= 1.0 for x in tight + wide))
        self.assertIn("same *average* teleportation fidelity",
                      self.text)
        self.assertIn("identical averages, wildly different "
                      "consistencies", self.text)

    def test_flag1_variance_ratio_bound_and_missing_absolutes(self):
        # FLAG: ratio stated, absolutes absent -- nothing in the
        # note lets a reader recompute 40,000x, and the figure is
        # sourced to the press summary, not the abstract.
        self.assertIn("The ScienceAlert reporting (Oct 13, 2026) "
                      "emphasizes", self.text)
        # No decimal fidelity/variance/magic value appears anywhere.
        self.assertIsNone(re.search(r"fidelity of 0\.\d", self.text))
        self.assertIsNone(re.search(r"variance of 0\.\d", self.text))
        # What arithmetic does give: fidelity in [0,1] with mean mu
        # has variance <= mu(1-mu) <= 1/4, so a 40,000x ratio caps
        # the smaller variance at 6.25e-6 (sd <= 0.0025) -- the
        # tight distribution must be very tight indeed.
        self.assertAlmostEqual(0.25 / self.var_ratio, 6.25e-6,
                               places=12)
        self.assertAlmostEqual(math.sqrt(0.25 / self.var_ratio),
                               0.0025, places=12)
        for mu in (0.1, 0.3, 0.5, 0.7, 0.9):
            self.assertLessEqual(mu * (1 - mu), 0.25)
        # Unquantified companions: growth trend and magic dip.
        self.assertIn("fidelity improving as the system grows",
                      self.text)
        self.assertIn("Magic even dips transiently at the fidelity "
                      "peak", self.text)
        self.assertIsNone(re.search(r"dips? by [\d.]+", self.text))

    # --- flags: framing tensions asserted at true state -----------
    def test_flag3_established_heading_vs_caveats(self):
        # FLAG: "(established)" heading stands alongside preprint /
        # not peer-reviewed / abstract-only caveats, and "fails
        # equally" alongside "same average fidelity".  The note
        # flags the headline tension itself; assert both sides are
        # present rather than silently harmonising them.
        self.assertIn("## The finding (established)", self.text)
        self.assertIn("not yet peer-reviewed", self.text)
        self.assertIn("magic-free Clifford scrambler *fails "
                      "equally*", self.text)
        self.assertIn("same *average* teleportation fidelity",
                      self.text)
        self.assertIn("more careful than the press headline",
                      self.text)

    def test_flag4_interpretive_claims_stay_in_interpretive_lane(self):
        # FLAG-adjacent: strongest language lives after the
        # interpretive heading; the finding section claims no
        # perfect fidelity.
        finding, _, reading = self.text.partition(
            "## The Cloud-9 reading (interpretive)")
        self.assertIn("perfectly legible", reading)
        self.assertIn("fastest scramblers in nature", reading)
        self.assertNotIn("perfectly legible", finding)
        self.assertNotIn("fidelity of 1", self.text)
        self.assertIn("Scrambling is not erasure", reading)


if __name__ == "__main__":
    unittest.main()
