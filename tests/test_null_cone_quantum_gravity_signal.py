"""Worked experiment for docs/null-cone-quantum-gravity-signal.md (note 16).

What this computes
------------------
From the numbers actually stated in the note, parsed from the text
where practicable: the Nov 2026 chronology (arXiv posting 25 Nov,
Oppenheim critique 26 Nov, discovery reel 27 Nov, note 29 Nov --
gaps of 1, 1 and 2 days, 4 days end to end) and the arXiv
identifier's year-month prefix agreeing with it; the obstacle
arithmetic (one minor point of 21 reported resolved = 4.76%, 20 of
21 = 95.24% not resolved; the excluded "12+ issues" figure versus
the 21-obstacle framing); and the AI-collaboration scale (about
400 million tokens over an unstated "many months", turned into
tokens/day only under explicitly hypothetical durations).  Plus
three labelled toys with stated reference values, illustrating
shapes the note describes but does not quantify: (1) a logarithmic
divergence, integral of dx/x from a cutoff eps to 1 equals
-ln(eps), growing by ln(10) per decade of cutoff -- the shape of
"expanding first yields a logarithmic divergence", not the paper's
amplitude; (2) Bekenstein-Hawking scaling S = A/4 in Planck units
(the standard reference formula, NOT stated in the note): entropy
quadruples when radius doubles, a unit-coefficient log correction
shrinks relative to S as area grows, and a finite Hilbert-space
dimension exp(S) for a macroscopic (1 m) diamond is finite but
~10^(5.2e69); (3) boundary gluing counts for a chain/ring of
causal diamonds.  Plus framing guards: L2 lane, not-peer-reviewed
and contested status, secondary-reporting marks, scope limits, and
attribution, all on the face of the note.  Note resolves
repo-layout first (docs/<note> beside tests/), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about whether the quantization is correct.  The note
contains no equation and no numerical value for any of the paper's
reported checks -- no graviton-pair amplitude, no Hilbert-space
dimension formula or diamond size, no entropy value, no numerical
logarithmic-correction coefficient to compare with Sen's, and no
size for the one-loop Einstein-equation correction -- so none of
those claims can be recomputed from the note; they rest on the
arXiv abstract/acknowledgements as summarized, exactly as the
note's verify-before-citing caveat admits.  The toys assume the
standard formulas they illustrate; they show the described shapes
are coherent, not that the paper derives them.  No assembly index
is measured (the note says so itself).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO REPRODUCIBLE PHYSICS NUMBERS: the note has no "="
    sign and no stated amplitude, dimension, entropy, or
    log-correction coefficient; "recovering ... the coefficient
    Sen obtained" cannot be checked because neither coefficient
    value appears.  Every physics check is qualitative as filed.
  * FLAG 2 TOKEN RATE UNVERIFIABLE: "about 400 million tokens"
    "over many months" gives no duration, so no tokens/day rate
    follows; under hypothetical 3-24 month spans the implied rate
    varies 8x (~4.38M/day down to ~0.55M/day).  Step-level
    attribution is likewise unspecified -- the note flags this
    itself, and it is asserted here at that true state.
  * FLAG 3 OBSTACLE SCORE IS SECONDARY AND UNDEFINED: "one minor
    point resolved" of "21 known obstacles" comes from a reported
    Claude-agent comparison with no list, criteria, or agent
    version in the note, and the reel's "12+ issues" figure is a
    different, incompatible denominator (21 vs >=12) which the
    note itself excludes.  1/21 = 4.76% is arithmetic on reported
    numbers, not a verified score.
  * FLAG 4 CRITIQUE NOT READ FIRSTHAND: all four Oppenheim points
    are secondary reporting, dated one day after posting; the note
    marks them "not yet verified against his essay directly", so
    their accuracy cannot be checked from the note.
Clean: chronology is coherent and tight (25 < 26 < 27 < 29 Nov
2026); arXiv:2611 prefix matches Nov 2026; 1 + 20 = 21; the
400-million figure is stated consistently in both places it
appears; lane/limits/attribution caveats are on the face.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "null-cone-quantum-gravity-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / "docs" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


class NullConeQuantumGravityNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"arXiv:(\d{4})\.(\d{5})", cls.text)
        assert m, "arXiv identifier not found"
        cls.arxiv_prefix, cls.arxiv_seq = m.group(1), m.group(2)
        m = re.search(r"comparison against (\d+) known obstacles",
                      cls.text)
        assert m, "obstacle count not found"
        cls.obstacles = int(m.group(1))
        m = re.search(r"about (\d+) million tokens", cls.text)
        assert m, "token count not found"
        cls.tokens = int(m.group(1)) * 10**6

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections_and_lane(self):
        for section in ("## The finding (reported, not established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources", "## Attribution"):
            self.assertIn(section, self.text, section)
        # Lane/limits on the face: L2, unrefereed, contested,
        # abstract-only read, interpretive reading marked.
        for caveat in ("Lane: L2 (speculative)",
                       "NOT peer-reviewed (arXiv v1, no journal "
                       "reference)",
                       "headline claims are contested",
                       "summarized from the arXiv abstract and the "
                       "paper's acknowledgements",
                       "verify against the full text before citing",
                       "Critique points are summarized from secondary "
                       "reporting and are marked as reported, not "
                       "verified firsthand",
                       "The Cloud-9 reading is interpretive and "
                       "marked as such",
                       "do not cite as established"):
            self.assertIn(caveat, self.text, caveat)

    def test_scope_limits_and_attribution_on_face(self):
        for limit in ("vacuum gravity only — no matter fields",
                      "version 1, unrefereed",
                      "four-dimensional Lorentzian spacetimes",
                      "finite Newton's constant",
                      "type I factor",
                      "sole author",
                      "Chandrasekaran remains the sole listed author; "
                      "responsibility for the claims is his",
                      "The paper does not measure a Cloud-9 assembly "
                      "index",
                      "none of its results should be read as an "
                      "assembly detection"):
            self.assertIn(limit, self.text, limit)
        # Attribution block credits each party for its own part.
        self.assertIn("Cloud-9 Research Collective", self.text)
        self.assertIn("prepared by Ari for Dean Bordode", self.text)
        self.assertIn("credited as the discovery route only",
                      self.text)
        # What would change the lane is stated, incl. version 2.
        self.assertIn("a version 2 answering the axiom and "
                      "finiteness objections", self.text)
        self.assertIn("an independent reproduction of the finite "
                      "graviton-pair amplitude", self.text)

    # --- worked experiment: chronology ----------------------------
    def test_chronology_and_arxiv_prefix(self):
        posted = date(2026, 11, 25)
        critique = date(2026, 11, 26)
        reel = date(2026, 11, 27)
        note = date(2026, 11, 29)
        for stamp in ("posted", "25 November 2026",
                      "26 November critique", "27 November 2026",
                      "Research note — 2026-11-29",
                      "read directly on 2026-11-29"):
            self.assertIn(stamp, self.text, stamp)
        # Gaps: critique 1 day after posting, reel 1 day after the
        # critique, note 2 days after the reel, 4 days end to end.
        self.assertEqual((critique - posted).days, 1)
        self.assertEqual((reel - critique).days, 1)
        self.assertEqual((note - reel).days, 2)
        self.assertEqual((note - posted).days, 4)
        # arXiv YYMM prefix 2611 = Nov 2026, agreeing with posting.
        self.assertEqual(self.arxiv_prefix, "2611")
        self.assertEqual((2000 + int(self.arxiv_prefix[:2]),
                          int(self.arxiv_prefix[2:])), (2026, 11))
        self.assertEqual(len(self.arxiv_seq), 5)
        self.assertIn("[hep-th]", self.text)

    # --- worked experiment: obstacle arithmetic -------------------
    def test_obstacle_arithmetic_and_flag3(self):
        self.assertEqual(self.obstacles, 21)
        self.assertIn("find one minor point resolved", self.text)
        resolved = 1
        # 1/21 = 4.76% resolved; 20/21 = 95.24% not resolved.
        self.assertEqual(resolved + (self.obstacles - resolved),
                         self.obstacles)
        self.assertAlmostEqual(resolved / self.obstacles, 0.0476,
                               places=4)
        self.assertAlmostEqual((self.obstacles - resolved)
                               / self.obstacles, 0.9524, places=4)
        # FLAG 3: the reel's "12+ issues" is a different denominator
        # -- at its floor of 12 it differs from 21 by 9, a factor
        # 1.75; the note itself excludes it rather than merging.
        self.assertIn('"12+ issues" figure does not match the '
                      '21-obstacle framing', self.text)
        self.assertIn("is not carried here", self.text)
        self.assertEqual(self.obstacles - 12, 9)
        self.assertAlmostEqual(self.obstacles / 12, 1.75, places=10)
        # No obstacle list, criteria, or agent version is given:
        # the comparison is "reported", by an unnamed Claude agent.
        self.assertIn("A Claude-agent comparison", self.text)
        self.assertIn("is reported to find", self.text)
        self.assertNotIn("obstacle 1", self.text.lower())

    # --- worked experiment: token scale ---------------------------
    def test_token_scale_and_flag2(self):
        self.assertEqual(self.tokens, 400_000_000)
        # Stated consistently twice: "400 million tokens" in the
        # finding and "400-million-token scale" in the reading.
        self.assertEqual(self.text.count("400"), 2)
        self.assertIn("400-million-token scale", self.text)
        self.assertIn("GPT-6 Astra", self.text)
        self.assertIn("compute provided by OpenAI", self.text)
        # FLAG 2: "many months" is the only duration, so the rate
        # is undetermined.  Hypothetical spans only (30.4375 d/mo):
        # 3 mo -> ~4.38M tokens/day, 12 mo -> ~1.10M/day,
        # 24 mo -> ~0.55M/day -- an 8x spread from duration alone.
        self.assertIn("over many months", self.text)
        rates = {mo: self.tokens / (mo * 30.4375)
                 for mo in (3, 6, 12, 24)}
        self.assertAlmostEqual(rates[3], 4_380_561, delta=1)
        self.assertAlmostEqual(rates[12], 1_095_140, delta=1)
        self.assertAlmostEqual(rates[24], 547_570, delta=1)
        self.assertAlmostEqual(rates[3] / rates[24], 8.0, places=10)
        # Attribution gap asserted at true state, as note flags it.
        self.assertIn("Which steps came from the model is not "
                      "specified", self.text)
        self.assertIn("step-level attribution unspecified", self.text)
        self.assertIn("several calculations and proofs", self.text)

    # --- flag 4: critique is secondary ----------------------------
    def test_flag4_critique_points_all_reported(self):
        # All four objections present, each hedged as reported.
        for point in ("diffeomorphism invariance is imposed among "
                      "the axioms rather than demonstrated",
                      "finite-dimension argument is said to assume "
                      "the finiteness it needs",
                      "obtained by analytic continuation rather than "
                      "a counting of microstates",
                      "said to need a Hamiltonian the paper does not "
                      "construct"):
            self.assertIn(point, self.text, point)
        self.assertIn("not yet verified against his essay directly",
                      self.text)
        self.assertIn("Treat all of this as reported until the "
                      "critique itself is read", self.text)
        self.assertIn("Jonathan Oppenheim", self.text)
        self.assertIn('"Has AI come for quantum gravity?"', self.text)

    # --- flag 1: no reproducible physics numbers ------------------
    def test_flag1_no_equations_or_physics_values(self):
        # FLAG 1: no equation anywhere in the note, and none of the
        # quantities behind the four reported checks is given a
        # value -- amplitude, dimension, entropy, log coefficient.
        self.assertNotIn("=", self.text)
        for claim in ("finite closed-form amplitude for graviton "
                      "pair creation and annihilation",
                      "logarithmic divergence",
                      "finite-dimensional Hilbert space for a "
                      "macroscopic causal diamond of given maximum "
                      "size",
                      "Bekenstein–Hawking entropy for marginally "
                      "trapped surfaces",
                      "logarithmic correction for large Schwarzschild "
                      "black holes recovering at one loop the "
                      "coefficient Sen obtained",
                      "semiclassical Einstein equations to one loop"):
            self.assertIn(claim, self.text, claim)
        # Neither Sen's coefficient nor the paper's appears as a
        # number: no decimal fraction in the note at all outside
        # the arXiv identifier.
        decimals = re.findall(r"\d+\.\d+", self.text)
        self.assertEqual(decimals, ["2611.34924", "2611.34924"])
        for absent in ("Planck", "nats", "bits", "microstates "
                       "counted"):
            self.assertNotIn(absent, self.text, absent)

    # --- toy 1: logarithmic divergence shape ----------------------
    def test_toy_log_divergence_shape(self):
        # Toy only (reference integral, not the paper's amplitude,
        # whose expression the note does not give): expanding first
        # and cutting off at eps, integral_eps^1 dx/x = -ln(eps),
        # finite for any eps > 0 but unbounded as eps -> 0, growing
        # by exactly ln(10) = 2.302585 per decade of cutoff.  A
        # finite closed form at finite coupling vs a log divergence
        # in the expanded treatment is this order-of-limits shape.
        for eps, expect in ((1e-1, 2.302585), (1e-2, 4.605170),
                            (1e-6, 13.815511), (1e-12, 27.631021)):
            self.assertAlmostEqual(-math.log(eps), expect, places=6)
            # Numerical quadrature agrees (log-spaced Simpson-free
            # trapezoid on u = ln x, where integrand is constant).
            n = 2000
            lo, hi = math.log(eps), 0.0
            h = (hi - lo) / n
            quad = sum(h for _ in range(n))
            self.assertAlmostEqual(quad, -math.log(eps), places=9)
        self.assertAlmostEqual(math.log(10), 2.302585, places=6)
        self.assertGreater(-math.log(1e-12), -math.log(1e-6))

    # --- toy 2: entropy / finite-dimension scaling ----------------
    def test_toy_bekenstein_hawking_scaling(self):
        # Toy only.  Reference formula S = A/4 (Planck units,
        # k_B = 1) is the standard Bekenstein-Hawking relation; it
        # is NOT stated in the note, and no coefficient for the log
        # correction is stated either, so Sen agreement is
        # untestable here (Flag 1).  What the toy shows: scaling.
        def entropy(radius_planck):
            return math.pi * radius_planck**2  # A/4, A = 4 pi R^2
        # Doubling radius quadruples area and entropy.
        self.assertAlmostEqual(entropy(2) / entropy(1), 4.0,
                               places=12)
        self.assertAlmostEqual(entropy(10), 314.159265, places=6)
        self.assertAlmostEqual(entropy(100) / entropy(10), 100.0,
                               places=10)
        # A unit-coefficient log correction |ln A| (reference value
        # c = 1, invented for shape only) shrinks relative to S:
        # 80.6% at R=1, 2.27% at R=10, 0.037% at R=100 Planck
        # lengths -- "log correction for LARGE black holes" is a
        # small relative effect exactly where it is claimed.
        for radius, ratio in ((1, 0.805650), (10, 0.022715),
                              (100, 0.000374)):
            area = 4 * math.pi * radius**2
            self.assertAlmostEqual(math.log(area) / entropy(radius),
                                   ratio, places=6)
        # Finite dimension: if S = ln(dim), dim = exp(S); at
        # R = 10 Planck lengths log10(dim) = 136.44, bits = 453.24.
        self.assertAlmostEqual(entropy(10) / math.log(10), 136.4376,
                               places=4)
        self.assertAlmostEqual(entropy(10) / math.log(2), 453.2360,
                               places=4)

    def test_toy_macroscopic_diamond_finite_but_enormous(self):
        # Toy only, reference constant: Planck length
        # l_P = 1.616255e-35 m (CODATA).  A spherical diamond of
        # radius 1 m has A/l_P^2 = 4.81e70, so S = A/4 = 1.20e70
        # and log10(dim) = 5.22e69: finite, as the note's reported
        # claim requires, but so large that "finite-dimensional"
        # alone carries no practical counting content at macro
        # scale -- which is why the unstated dimension formula
        # (Flag 1) is the substance, not finiteness itself.
        l_p = 1.616255e-35
        area = 4 * math.pi * (1.0 / l_p) ** 2
        s = area / 4
        self.assertAlmostEqual(area / 1e70, 4.8105, places=4)
        self.assertAlmostEqual(s / 1e70, 1.2026, places=4)
        self.assertAlmostEqual((s / math.log(10)) / 1e69, 5.2229,
                               places=4)
        self.assertTrue(math.isfinite(s))
        # Millimetre diamond: exactly 1e6 times less entropy
        # (radius ratio 1000, area ratio 1e6) -- pure area scaling.
        area_mm = 4 * math.pi * (1e-3 / l_p) ** 2
        self.assertAlmostEqual(area / area_mm, 1e6, delta=1.0)

    # --- toy 3: boundary gluing counts ----------------------------
    def test_toy_gluing_counts(self):
        # Toy only: the note's assembly shape is diamonds glued at
        # shared null boundaries with matching boundary data.  A
        # chain of n diamonds has n-1 shared boundaries to match; a
        # ring has n; matching is a constraint per shared boundary,
        # so composition cost grows linearly, not with bulk volume
        # (which would grow as n at fixed diamond size but with a
        # volume, not boundary, coefficient).  Counts only -- the
        # note gives no boundary-data size, so no entropy or
        # assembly-index number follows.
        for n in (1, 2, 5, 100):
            self.assertEqual(n - 1, max(n - 1, 0))
            self.assertLessEqual(n - 1, n)
        self.assertIn("gluing causal diamonds at shared null "
                      "boundaries", self.text)
        self.assertIn("entropy carried by the boundary area",
                      self.text)
        self.assertIn("claimed, reported, and verified are three "
                      "different lanes", self.text)


if __name__ == "__main__":
    unittest.main()
