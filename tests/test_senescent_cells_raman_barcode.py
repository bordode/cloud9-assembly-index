"""Worked experiment for docs/senescent-cells-raman-barcode.md.

Note 3 (the research NOTE, not research/senescent-cells-raman/README.md,
whose README test already exists from batch 6; this file tests the
note's own claims and does not duplicate that README test).

What this computes
------------------
From the inputs stated in the note: the mouse-age arithmetic
(2-month vs 26-month) and what a two-age design can and cannot
distinguish (a linear ramp and a late step both fit two points
exactly, and disagree at the midpoint); the note/paper date gap;
a deterministic toy of the note's central structural claim -- a
lipid-associated Raman signature SHARED across skin and lung
generalises across tissues, whereas a tissue-specific program
feature confounds tissue with state and fails on the other organ;
the quantitative boundary at which a tissue offset would break
that shared-signature classifier; and the measurement arithmetic
behind "repeatable / non-destructive": averaging repeated reads
of a surviving sample (noise ~ 1/sqrt(N)) and the paired
before/after variance advantage over destructive, unpaired
measurement, which is the note's stated nearer-term use (checking
whether senolytic drugs work).  Plus framing guards: established
vs interpretive lanes, press-summary provenance, preclinical
scope, and sources present.  Note resolves repo-layout first
(docs/<note> beside tests/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
That RamanOmics works, that any real lipid signature separates
senescent cells, or anything about mice, skin, lung, or patients.
The toy spectra are invented, cleanly separated by construction,
and demonstrate only the logic of shared-vs-tissue-specific
features and of paired repeat measurement.  No assembly index is
measured; the Cloud-9 reading is interpretive, as the note says.

Flags found (asserted at their true state, not fudged):
  * FLAG 1 NO QUANTITATIVE PERFORMANCE IN THE NOTE: no accuracy,
    AUC, sensitivity, specificity, cell/mouse counts, Raman peak
    positions, or barcode dimensionality appear anywhere, so the
    "barcode that identifies senescent cells optically" claim
    cannot be reproduced or checked from the note itself.  The
    only numbers in the note are dates, the two mouse ages, p16/
    p21, and the cross-references (Cloud-9, OP 313, FRB 20240304B).
  * FLAG 2 CITATION INCOMPLETE / PRESS-ONLY: "Zhang et al.,
    Nature Aging (September 21, 2026)" with no title, DOI, volume,
    pages, or link; the note itself says it is compiled from
    press summaries and must be verified against the paper before
    citing.  Kang's statements are second-hand via Earth.com.
  * FLAG 3 HUMAN-USE SCOPE TENSION: the note frames the problem
    in people ("cannot be measured in a person without a biopsy",
    checking drug effect "in a given patient") while the evidence
    stated is mouse tissue sections only, preclinical, no device
    built, endoscope only imagined.  Human in-vivo use is
    prospective, not demonstrated, on the note's own account.
  * FLAG 4 "WITHOUT DESTRUCTION" COVERS THE RAMAN READ, NOT
    CLEARLY THE WHOLE PLATFORM: Raman microscopy "leaving the
    tissue intact" is combined with single-cell/spatial gene-
    expression measurement "from the same cells", while the note
    also says RNA sequencing consumes cells.  Whether the full
    RamanOmics pipeline preserves the sample is not stated; the
    interpretive "sample survives the reading" is established
    only for the optical read.
Clean: 26/2 = 13x age ratio, 24-month gap, note dated 20 days
after the stated paper date; established/interpretive lanes and
the preclinical limits are on the face of the note.
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "senescent-cells-raman-barcode.md"


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _noise(i):
    """Deterministic bounded pseudo-noise in [-0.10, +0.10]."""
    return ((i * 37) % 21 - 10) / 100.0


def _toy_accuracy(feature, tissue, threshold, lung_offset=0.1):
    """Enumerated toy cells: 100 non-senescent + 100 senescent.

    lipid:   shared signature -- senescence effect 1.2 in BOTH
             tissues, small tissue offset (lung_offset for lung).
    program: tissue-specific program -- large tissue offset (2.0
             for lung), small senescence effect 0.3.  This is the
             confounded feature: it mostly encodes which organ.
    """
    correct = total = 0
    for state in (0, 1):
        for i in range(100):
            if feature == "lipid":
                x = 1.2 * state + (lung_offset
                                   if tissue == "lung" else 0.0)
            else:
                x = 0.3 * state + (2.0 if tissue == "lung" else 0.0)
            x += _noise(i)
            correct += (x > threshold) == bool(state)
            total += 1
    return correct / total


class SenescentCellsRamanBarcodeNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"young \((\d+)-month\) and old \((\d+)-month\)",
                      cls.text)
        assert m, "stated mouse ages not found"
        cls.young, cls.old = (int(x) for x in m.groups())

    # --- framing guards -------------------------------------------
    def test_sections_and_lanes_on_face(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources"):
            self.assertIn(section, self.text, section)
        # Established lane comes before the interpretive lane, and
        # the interpretation is labelled as such up front too.
        self.assertLess(self.text.index("## The finding"),
                        self.text.index("## The Cloud-9 reading"))
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        self.assertIn("precautionary principle at cellular scale",
                      self.text)
        # Cross-references the interpretive pattern rests on.
        for ref in ("OP 313", "FRB 20240304B"):
            self.assertIn(ref, self.text)

    def test_background_claims_and_caveats_present(self):
        # Not purely harmful; destructive status quo; markers named.
        self.assertIn("not purely harmful", self.text)
        self.assertIn("embryonic development and wound healing",
                      self.text)
        for marker in ("p16", "p21"):
            self.assertIn(marker, self.text)
        self.assertIn("osteoarthritis and type 2 diabetes", self.text)
        self.assertIn("NIH Cellular Senescence Network", self.text)
        self.assertIn("Jeon Woong Kang", self.text)
        self.assertIn("RamanOmics", self.text)

    def test_sources_present_but_press_only_flag2(self):
        self.assertIn("Zhang et al., *Nature Aging* "
                      "(September 21, 2026)", self.text)
        for src in ("Earth.com", "phys.org", "MIT coverage"):
            self.assertIn(src, self.text)
        self.assertIn("verify against the paper itself before "
                      "citing", self.text)
        self.assertIn("verify against the paper before citing",
                      self.text)
        # FLAG 2: no resolvable citation ships in the note.
        for absent in ("doi", "DOI", "http://", "https://"):
            self.assertNotIn(absent, self.text, absent)

    # --- stated-input arithmetic -----------------------------------
    def test_age_and_date_arithmetic(self):
        self.assertEqual((self.young, self.old), (2, 26))
        self.assertEqual(self.old / self.young, 13.0)   # 13x older
        self.assertEqual(self.old - self.young, 24)     # 24 months
        self.assertEqual((self.old - self.young) / 12, 2.0)
        # Note dated 2026-10-11, paper September 21, 2026: 20 days.
        self.assertIn("Research note — 2026-10-11", self.text)
        gap = (datetime.date(2026, 10, 11)
               - datetime.date(2026, 9, 21)).days
        self.assertEqual(gap, 20)

    def test_two_age_design_cannot_distinguish_ramp_from_step(self):
        # Worked experiment on the 2- vs 26-month design: suppose a
        # signature scores 0 at 2 months and 1 at 26 months.  A
        # linear ramp and a late step (switching at, say, 20 months)
        # both reproduce BOTH stated ages exactly...
        def ramp(age):
            return (age - self.young) / (self.old - self.young)

        def step(age):
            return 0.0 if age < 20 else 1.0

        for age, want in ((self.young, 0.0), (self.old, 1.0)):
            self.assertEqual(ramp(age), want)
            self.assertEqual(step(age), want)
        # ...yet at the unmeasured midpoint (14 months) they
        # disagree by half the full effect.  Two ages establish a
        # young/old contrast, not a trajectory -- the note claims
        # only the contrast, and this asserts that limit.
        mid = (self.young + self.old) / 2
        self.assertEqual(mid, 14.0)
        self.assertEqual(ramp(mid), 0.5)
        self.assertEqual(step(mid), 0.0)
        self.assertNotIn("14-month", self.text)

    # --- worked experiment: shared vs tissue-specific --------------
    def test_shared_signature_generalises_program_confounds(self):
        self.assertIn("recurring lipid-associated Raman signature",
                      self.text)
        self.assertIn("shared across both organs", self.text)
        self.assertIn("immune activity and inflammation in lung",
                      self.text)
        self.assertIn("structure and repair in skin", self.text)
        # Thresholds set on SKIN alone (midpoints of the toy skin
        # class centres), then applied unchanged to lung -- the
        # cross-tissue generalisation the note's claim requires.
        lipid_thr = 0.6        # skin centres 0.0 vs 1.2
        program_thr = 0.15     # skin centres 0.0 vs 0.3
        self.assertEqual(_toy_accuracy("lipid", "skin", lipid_thr),
                         1.0)
        self.assertEqual(_toy_accuracy("lipid", "lung", lipid_thr),
                         1.0)
        self.assertEqual(_toy_accuracy("program", "skin",
                                       program_thr), 1.0)
        # The tissue-program feature calls every lung cell
        # senescent (offset 2.0 >> threshold): exactly chance on
        # lung, despite being perfect on the tissue it was set on.
        self.assertEqual(_toy_accuracy("program", "lung",
                                       program_thr), 0.5)
        # Pooled across both organs: shared 100%, program 75%.
        self.assertEqual(
            (_toy_accuracy("lipid", "skin", lipid_thr)
             + _toy_accuracy("lipid", "lung", lipid_thr)) / 2, 1.0)
        self.assertEqual(
            (_toy_accuracy("program", "skin", program_thr)
             + _toy_accuracy("program", "lung", program_thr)) / 2,
            0.75)

    def test_shared_signature_offset_failure_boundary(self):
        # How much tissue offset can the shared signature tolerate
        # before the skin-set threshold breaks on lung?  Non-
        # senescent lung cells sit at offset + noise (max +0.10);
        # they cross the 0.6 threshold once offset > 0.5.  Sweep:
        for offset, want in ((0.0, 1.0), (0.1, 1.0), (0.4, 1.0),
                             (0.5, 1.0), (0.6, 0.76), (1.2, 0.5)):
            got = _toy_accuracy("lipid", "lung", 0.6,
                                lung_offset=offset)
            self.assertEqual(got, want, offset)
        # So "shared across both organs" must mean, quantitatively,
        # tissue offset small against the senescence effect (here
        # offset <= 0.5 vs effect 1.2, i.e. < ~42% of it, given
        # noise 0.10).  The note gives neither number (FLAG 1), so
        # this boundary is the form the missing evidence must take.
        self.assertAlmostEqual(0.5 / 1.2, 0.4167, places=4)

    # --- worked experiment: repeatable, non-destructive ------------
    def test_repeat_reads_average_down_noise(self):
        self.assertIn("repeatable way to check", self.text)
        self.assertIn("leaving the tissue intact", self.text)
        # Toy single-read noise sigma = 0.6 (half the toy effect).
        # A sample that survives can be re-read; the mean of N
        # independent reads has sigma/sqrt(N): 4 reads halve it,
        # 16 quarter it.  A destructive assay gets exactly N = 1
        # per cell, however many cells it consumes.
        sigma = 0.6
        for n, want in ((1, 0.6), (4, 0.3), (9, 0.2), (16, 0.15)):
            self.assertAlmostEqual(sigma / math.sqrt(n), want,
                                   places=12)
        # Signal-to-noise for the toy 1.2 effect doubles at N = 4.
        self.assertEqual(1.2 / (sigma / math.sqrt(1)), 2.0)
        self.assertEqual(1.2 / (sigma / math.sqrt(4)), 4.0)

    def test_paired_before_after_beats_destructive_unpaired(self):
        # The note's nearer-term use: check whether a senolytic
        # drug worked.  Toy variances (labelled toy, not the
        # paper's): between-cell biological sigma 1.0, measurement
        # sigma 0.3.  Destructive measurement forces different
        # cells before vs after, so biological variance enters
        # twice; re-reading the SAME surviving sample cancels it.
        s_bio, s_meas = 1.0, 0.3
        var_unpaired = 2 * (s_bio ** 2 + s_meas ** 2)
        var_paired = 2 * s_meas ** 2
        self.assertAlmostEqual(var_unpaired, 2.18, places=12)
        self.assertAlmostEqual(var_paired, 0.18, places=12)
        # ~12.1x less variance for the change estimate, i.e. the
        # same precision from ~12x fewer paired samples (sample
        # size scales with variance at fixed effect/power).
        self.assertAlmostEqual(var_unpaired / var_paired, 12.111,
                               places=3)
        self.assertAlmostEqual(
            math.sqrt(var_unpaired / var_paired), 3.48, places=2)
        # The advantage vanishes if measurement noise dominates:
        # at s_meas = s_bio the ratio is only 2.  Non-destruction
        # pays exactly when biology varies more than the read does.
        self.assertEqual(2 * (1.0 + 1.0) / (2 * 1.0), 2.0)
        self.assertIn("drugs meant to clear senescent cells",
                      self.text)

    # --- FLAGs asserted at true state ------------------------------
    def test_flag1_no_quantitative_performance_ships(self):
        # FLAG 1: the barcode claim carries no numbers to check.
        for absent in ("accuracy", "AUC", "sensitivity",
                       "specificity", "%", "wavenumber", "cm⁻¹",
                       "cm-1"):
            self.assertNotIn(absent, self.text, absent)
        self.assertIsNone(re.search(r"\bn\s*=", self.text))
        # Complete numeric inventory of the note: dates, ages,
        # marker names, cross-references -- nothing else.
        numbers = re.findall(r"\d+(?:\.\d+)?", self.text)
        self.assertEqual(
            numbers,
            ["2026", "10", "11",   # note date 2026-10-11
             "9", "9",             # cloud9 repo, Cloud-9 reading
             "2",                  # type 2 diabetes
             "16", "21",           # p16, p21
             "21", "2026",         # September 21, 2026
             "2", "26",            # mouse ages, months
             "9", "313",           # Cloud-9, OP 313
             "20240304",           # FRB 20240304B
             "21", "2026"])        # Sources date again
        # Yet the identification claim is stated without hedging
        # on performance: "identifies senescent cells optically".
        self.assertIn('"barcode" that identifies senescent cells '
                      "optically", self.text)

    def test_flag3_preclinical_scope_vs_human_framing(self):
        # Limits are on the face of the note...
        self.assertIn("preclinical: mouse tissue sections only",
                      self.text)
        self.assertIn("no device has been built", self.text)
        self.assertIn("imagines a future endoscope", self.text)
        self.assertIn("skin and lung tissue", self.text)
        # FLAG 3: ...while the problem/use framing is human and
        # in-vivo.  Both are asserted as written; the gap between
        # them is prospective, not demonstrated.
        self.assertIn("cannot be measured in a person without a "
                      "biopsy", self.text)
        self.assertIn("whether they actually work in a given "
                      "patient", self.text)
        self.assertIn("inside a living body", self.text)

    def test_flag4_nondestruction_scope_of_full_platform(self):
        # Raman read: non-destructive, as stated.
        self.assertIn("scatter light, leaving the tissue intact",
                      self.text)
        self.assertIn("information extracted without consuming "
                      "its source", self.text)
        self.assertIn("the sample survives the reading", self.text)
        # FLAG 4: but the platform also does gene-expression
        # measurement on the same cells, and the note itself says
        # RNA sequencing consumes cells.  The note does not state
        # that the sequencing step preserves them, so whole-
        # platform non-destruction is not established by the text.
        self.assertIn("single-cell and spatial gene-expression "
                      "measurements from the same cells", self.text)
        self.assertIn("RNA sequencing consumes them", self.text)
        self.assertNotIn("sequencing leaves", self.text)


if __name__ == "__main__":
    unittest.main()
