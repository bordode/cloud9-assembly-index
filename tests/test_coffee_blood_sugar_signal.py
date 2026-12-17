"""Worked experiment for docs/coffee-blood-sugar-signal.md (note 9).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: the PAMELA group arithmetic (1,059 drinkers + 99
non-drinkers = 1,158; shares and imbalance ratio); what that
imbalance does to precision -- one-case rate steps, the small
group's share of the variance of a difference in proportions,
standard-error inflation versus a balanced split of the same
1,158, and (at clearly hypothetical incidence rates, since the
note gives none) 95% CI half-widths / approximate 80%-power
detectable differences and odds-ratio CI factors, which is the
arithmetic behind the note's own "imprecise estimates" caveat;
the fasting-glucose thresholds in mg/dL and mmol/L; decade cup
counts under both readings of "at least two to three cups a day";
the caffaldehyde IC50 range (spread, ratio, geometric mean); and
a toy first-order adaptation model showing how an acute response
to a sustained input can average to near-flat over ten years --
the shape of the Cloud-9 reading, with invented time constants
labelled as invented.  Plus framing guards: lane/limit caveats on
the face of the note, chronology, and sources.  Note resolves
repo-layout first (docs/<note> beside tests/), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about whether coffee does or does not affect diabetes
risk.  The note states no incident-case counts, effect sizes,
confidence intervals, or p-values, so "did not differ
significantly" cannot be recomputed from it; the incidence rates
used for the precision arithmetic are hypothetical illustrations,
not PAMELA data.  The adaptation toy assumes the adaptation it
illustrates (its time constants are not in the note and not
measured here), so it shows the reading is coherent, not that it
is the mechanism.  No assembly index is measured.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 GLUCOSE BOUNDARY OVERLAPS AS WRITTEN: impaired fasting
    glucose is given as "110-126 mg/dL" and type 2 diabetes as
    ">=126 mg/dL", so exactly 126 mg/dL falls in both categories
    as written.  Presumably 110 to <126 was meant; the note does
    not say so.
  * FLAG 2 SIGNIFICANCE / SUGAR CLAIMS NOT REPRODUCIBLE FROM THE
    NOTE: no case counts, rates, effect estimate, CI, or p-value
    is stated for the drinker/non-drinker comparison or the
    with/without-sugar comparison (whose subgroup sizes are also
    absent), and the size of the original cohort -- hence how
    selective the 1,158 "maintained status" subset is -- is not
    given.  The null result rests entirely on the cited press
    summary, as the note's verify-before-citing caveat admits.
  * FLAG 3 ACARBOSE COMPARISON HAS NO COMPARATOR VALUE: the
    caffaldehydes are said to inhibit alpha-glucosidase "more
    potently than the diabetes drug acarbose", but only the
    caffaldehyde IC50 range (17.50-45.07 uM, one range for three
    compounds, so no per-compound values) is stated; acarbose's
    IC50 never appears, so the potency ordering cannot be checked
    from the note.
  * FLAG 4 DOSE WORDING IS AMBIGUOUS: "at least two to three cups
    a day" does not determine an upper bound -- read as a 2-3
    range it is ~7,300-10,950 cups over a decade, read as "at
    least" the decade total is >=7,300 with no stated ceiling.
    No one-cup group is described either.
Clean: 1,059 + 99 = 1,158 exactly; the small-group caveat is
arithmetically well founded (the 99 contribute 91.5% of the
variance of a rate difference; SEs are 1.79x a balanced split);
126 mg/dL = 6.99 mmol/L, the familiar 7.0 diabetes threshold;
Jan 2026 < Sept 2026 < 2026-10-14 chronology is coherent.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "coffee-blood-sugar-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _num(s):
    return float(s.replace(",", ""))


class CoffeeBloodSugarNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"Of the ([\d,]+) participants.*?([\d,]+) drank "
                      r"at least two to three cups a day and (\d+) "
                      r"drank none", cls.text, re.S)
        assert m, "stated group sizes not found"
        cls.total, cls.drinkers, cls.abstainers = (
            int(_num(x)) for x in m.groups())
        m = re.search(r"impaired fasting glucose \((\d+)–(\d+) "
                      r"mg/dL\) and type 2 diabetes \(≥(\d+) mg/dL",
                      cls.text)
        assert m, "stated glucose thresholds not found"
        cls.ifg_lo, cls.ifg_hi, cls.dm_lo = (int(x) for x in m.groups())
        m = re.search(r"IC₅₀ ([\d.]+)–([\d.]+) μM", cls.text)
        assert m, "stated IC50 range not found"
        cls.ic_lo, cls.ic_hi = (float(x) for x in m.groups())

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections_and_lane(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources"):
            self.assertIn(section, self.text, section)
        # Lane/limits on the face: press summary, verify first,
        # interpretive reading marked as such.
        self.assertIn("summarized from press reporting", self.text)
        self.assertIn("verify against the paper itself before citing",
                      self.text)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        self.assertIn("Mechanism work, not yet connected to outcomes",
                      self.text)

    def test_note_states_caveats(self):
        for caveat in ("observational design", "self-reported intake",
                       "no data on caffeine content or coffee type",
                       "small non-consumer group",
                       "imprecise estimates mean a real difference in "
                       "risk cannot be ruled out"):
            self.assertIn(caveat, self.text, caveat)

    def test_sources_present_and_chronology_coherent(self):
        self.assertIn("10.1016/j.numecd.2026.104987", self.text)
        self.assertIn("Nutrition, Metabolism and Cardiovascular "
                      "Diseases", self.text)
        self.assertIn("Beverage Plant Research", self.text)
        self.assertIn("not read against the paper", self.text)
        # Jan 2026 context < Sept 2026 press < note date 2026-10-14.
        self.assertIn("reported January 2026", self.text)
        self.assertIn("News-Medical, Sept 2026", self.text)
        self.assertIn("Research note — 2026-10-14", self.text)
        self.assertLess((2026, 1), (2026, 9))
        self.assertLess((2026, 9), (2026, 10))
        # Cohort descriptors as stated.
        self.assertIn("10-year follow-up", self.text)
        self.assertIn("adults 25–75, Monza, Italy", self.text)
        self.assertEqual(75 - 25, 50)          # 50-year age span
        self.assertEqual((25 + 75) / 2, 50.0)  # midpoint age 50

    # --- worked experiment: group arithmetic ----------------------
    def test_group_sizes_sum_and_shares(self):
        self.assertEqual((self.total, self.drinkers, self.abstainers),
                         (1158, 1059, 99))
        self.assertEqual(self.drinkers + self.abstainers, self.total)
        self.assertAlmostEqual(self.drinkers / self.total, 0.9145,
                               places=4)
        self.assertAlmostEqual(self.abstainers / self.total, 0.0855,
                               places=4)
        # ~10.7 drinkers per non-drinker.
        self.assertAlmostEqual(self.drinkers / self.abstainers,
                               10.697, places=3)

    def test_imbalance_precision_arithmetic(self):
        n1, n0 = self.drinkers, self.abstainers
        # One extra case moves the small group's rate by 1.01
        # percentage points, the large group's by only 0.094 pp --
        # the same 10.7x asymmetry.
        self.assertAlmostEqual(100.0 / n0, 1.0101, places=4)
        self.assertAlmostEqual(100.0 / n1, 0.0944, places=4)
        # Variance of a difference in proportions at a common rate p
        # is p(1-p)(1/n1 + 1/n0); the 99 contribute 91.45% of it
        # (exactly the drinkers' share of N, by algebra).
        share = (1.0 / n0) / (1.0 / n1 + 1.0 / n0)
        self.assertAlmostEqual(share, 0.9145, places=4)
        self.assertAlmostEqual(share, n1 / self.total, places=12)
        # Versus a balanced 579/579 split of the same 1,158, every
        # standard error is inflated by a factor 1.788, at any p.
        for p in (0.05, 0.10, 0.20, 0.30):
            se = math.sqrt(p * (1 - p) * (1.0 / n1 + 1.0 / n0))
            se_bal = math.sqrt(p * (1 - p) * 2.0 / (self.total / 2))
            self.assertAlmostEqual(se / se_bal, 1.7882, places=4)
        # Hypothetical incidence illustrations (NOT note data):
        # at p=10% the 95% CI for a rate difference is +/-6.18 pp
        # wide and ~8.83 pp is the approx. 80%-power detectable
        # difference (2.80 SE); an odds ratio's 95% CI spans a
        # multiplicative factor of ~1.99 either way.  That is the
        # arithmetic content of "cannot be ruled out".
        p = 0.10
        se = math.sqrt(p * (1 - p) * (1.0 / n1 + 1.0 / n0))
        self.assertAlmostEqual(1.96 * se, 0.0618, places=4)
        self.assertAlmostEqual(2.8016 * se, 0.0883, places=4)
        a, b = n1 * p, n1 * (1 - p)
        c, d = n0 * p, n0 * (1 - p)
        se_log_or = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
        self.assertAlmostEqual(math.exp(1.96 * se_log_or), 1.987,
                               places=3)
        # Even at a high hypothetical p=30%, +/-9.44 pp.
        se30 = math.sqrt(0.3 * 0.7 * (1.0 / n1 + 1.0 / n0))
        self.assertAlmostEqual(1.96 * se30, 0.0944, places=4)

    # --- worked experiment: thresholds ----------------------------
    def test_glucose_thresholds_and_flag1_boundary_overlap(self):
        self.assertEqual((self.ifg_lo, self.ifg_hi, self.dm_lo),
                         (110, 126, 126))
        # FLAG 1: as written, 126 mg/dL is in both categories.
        ifg = set(range(self.ifg_lo, self.ifg_hi + 1))
        self.assertIn(self.dm_lo, ifg)
        self.assertEqual(len(ifg), 17)  # integer mg/dL values 110..126
        self.assertEqual(self.ifg_hi - self.ifg_lo, 16)
        # Unit conversion (glucose: mmol/L = mg/dL / 18.01559):
        # 110 -> 6.11, 126 -> 6.99 (~ the standard 7.0 threshold),
        # band width 16 mg/dL = 0.89 mmol/L.
        self.assertAlmostEqual(self.ifg_lo / 18.01559, 6.11, places=2)
        self.assertAlmostEqual(self.dm_lo / 18.01559, 6.99, places=2)
        self.assertAlmostEqual(16 / 18.01559, 0.89, places=2)
        # Medication route into the diabetes definition is stated.
        self.assertIn("or antidiabetic medication", self.text)
        # Adjustment set as stated.
        self.assertIn("accounting for baseline age, sex, and glucose",
                      self.text)

    # --- worked experiment: dose over a decade --------------------
    def test_decade_cups_and_flag4_dose_wording(self):
        self.assertIn("at least two to three cups a day", self.text)
        # FLAG 4: range reading -> 7,300-10,950 cups per decade
        # (365 d/yr); "at least" reading -> >=7,300, no ceiling.
        # Either way the lower-bound contrast with 0 is 7,300 cups.
        self.assertEqual(2 * 365 * 10, 7300)
        self.assertEqual(3 * 365 * 10, 10950)
        # Leap days move this by only ~0.05%: 3,652-3,653 days.
        self.assertEqual(2 * 3652, 7304)
        self.assertLess(7304 / 7300 - 1, 0.001)
        # No intermediate (e.g. one-cup) group is described.
        self.assertNotIn("one cup", self.text)
        self.assertNotIn("1 cup", self.text)

    # --- worked experiment: caffaldehydes -------------------------
    def test_ic50_range_and_flag3_missing_comparator(self):
        self.assertEqual((self.ic_lo, self.ic_hi), (17.50, 45.07))
        # Three compounds (A, B, C), one range: spread 27.57 uM,
        # max/min ratio 2.58x, geometric mean 28.08 uM.  Lower IC50
        # = more potent, so the most potent is 17.50 uM -- but which
        # compound that is cannot be recovered from the note.
        self.assertIn("caffaldehydes A, B, and C", self.text)
        self.assertAlmostEqual(self.ic_hi - self.ic_lo, 27.57, places=2)
        self.assertAlmostEqual(self.ic_hi / self.ic_lo, 2.575, places=3)
        self.assertAlmostEqual(math.sqrt(self.ic_lo * self.ic_hi),
                               28.08, places=2)
        # FLAG 3: "more potently than ... acarbose" with no acarbose
        # IC50 anywhere -- exactly one uM figure (the range) exists.
        self.assertIn("more potently than the diabetes drug acarbose",
                      self.text)
        self.assertEqual(self.text.count("μM"), 1)
        self.assertEqual(len(re.findall(r"IC₅₀", self.text)), 1)

    # --- flag 2: the null cannot be recomputed --------------------
    def test_flag2_no_effect_numbers_in_note(self):
        self.assertIn("did not differ significantly", self.text)
        self.assertIn("no substantial difference between coffee taken "
                      "with or without sugar", self.text)
        # FLAG 2: none of the quantities needed to check either
        # claim is stated -- no CI, p-value, odds/hazard ratio,
        # percentage, or incident-case count.
        for absent in ("confidence interval", "p =", "p<", "p <",
                       "odds ratio", "hazard ratio", "%"):
            self.assertNotIn(absent, self.text, absent)
        # Sugar subgroup sizes and original cohort size likewise.
        self.assertNotIn("with sugar (", self.text)
        self.assertIn("maintained their coffee status", self.text)

    # --- toy: acute pulse vs sustained input ----------------------
    def test_toy_adaptation_averages_flat_over_decade(self):
        # Illustrative only: response to a sustained input decays
        # as exp(-t/tau); its mean over T=3,650 d is
        # (tau/T)(1 - exp(-T/tau)) of the acute response.  The note
        # gives no tau -- these values are invented to show shape.
        T = 3650.0
        means = {}
        for tau in (7.0, 30.0, 90.0, 365.0):
            means[tau] = (tau / T) * (1.0 - math.exp(-T / tau))
        self.assertAlmostEqual(means[7.0], 0.00192, places=5)
        self.assertAlmostEqual(means[30.0], 0.00822, places=5)
        self.assertAlmostEqual(means[90.0], 0.02466, places=5)
        self.assertAlmostEqual(means[365.0], 0.10000, places=5)
        # No adaptation (tau -> infinity) keeps the full acute
        # response as the decade mean: adaptation at tau=30 d
        # shrinks the long-run average ~122x, at tau=365 d only
        # 10x -- so the flat-line reading is sensitive to a time
        # constant nobody here has measured.
        self.assertAlmostEqual(1.0 / means[30.0], 121.7, delta=0.5)
        self.assertAlmostEqual(1.0 / means[365.0], 10.0, delta=0.1)
        # Discrete daily simulation agrees with the analytic mean.
        tau = 30.0
        sim = sum(math.exp(-day / tau) for day in range(3650)) / 3650
        self.assertAlmostEqual(sim, means[tau], delta=0.0005)
        # The note's own phrasing of the reading is present and
        # stays qualitative ("not the integral of ... a single
        # pulse"); the mixture claim is likewise unquantified
        # beyond "thousands of interlinked chemicals".
        self.assertIn("not the integral of its response to a single "
                      "pulse", self.text)
        self.assertIn("thousands of interlinked chemicals", self.text)
        self.assertIn("neutral to modestly protective", self.text)


if __name__ == "__main__":
    unittest.main()
