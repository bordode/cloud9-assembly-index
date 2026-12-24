"""Worked experiment + guards for docs/reprogramming-protein-design-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): OpenAI/Retro Bio's GPT-4b micro redesigned two
Yamanaka factors (SOX2, KLF4); over 30% of RetroSOX suggestions
outperformed wild-type SOX2 in human fibroblast screens despite
differing by more than 100 amino acids on average; 14 RetroKLF
variants beat the best RetroSOX-screen cocktails; combined
variants gave greater than 50-fold higher reprogramming-marker
expression than wild-type controls in vitro, late markers days
sooner, replication across donors/cell types/delivery methods,
and lower gamma-H2AX after doxorubicin.  Recomputes: the <70%
complement of >30%; >50-fold as >4,900% increase and >5.64
doublings; equal-split multiplicative decomposition (labelled
toy); ratio sensitivity to a near-zero baseline (labelled toy);
what >100-residue average divergence does/does not imply about
sequence identity without a stated length (labelled toys);
denominator ambiguity for >30% and for the count 14 (labelled
toys); binomial uncertainty at p=0.30 (labelled toy); and the
2025 report / 2026-12-03 reading chronology.  Files resolve
repo-layout first (parents[1]/docs/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether GPT-4b micro's variants actually perform as reported.
No company report, screen data, sequence, marker value, or
assay is fetched here.  The note states no denominator for the
30%, no total RetroKLF count behind the 14, no protein length
or identity percentage behind >100 amino acids, no named
marker/timepoint/baseline value behind >50-fold, no number of
days, no gamma-H2AX magnitude, and no donor/cell-type/delivery
counts, so none of those can be recomputed -- the tests assert
those absences plainly instead of filling them in.  No assembly
index is computed, matching the note's own limit.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 HEADLINE RATIOS HAVE NO DENOMINATORS OR BASELINES:
    ">30%" (of how many suggestions, by what margin, on which
    marker, at what timepoint?), "14 variants" (of how many
    tested, beating the best cocktail by how much?), and
    ">50-fold" (which marker(s), what wild-type baseline --
    ratios inflate as the baseline approaches zero) are all
    stated without the numbers needed to check or compare them.
  * FLAG 2 DIVERGENCE WITHOUT LENGTH: ">100 amino acids on
    average" carries no protein length, identity percentage,
    or distribution, so the depth of redesign cannot be
    expressed as a fraction from the note; an average also
    hides whether all variants are deep edits or a few are
    extreme.
  * FLAG 3 UNQUANTIFIED SECONDARY CLAIMS: "days sooner" (no
    day count), "lower gamma-H2AX" (no magnitude, dose, or
    timepoint), "replication across donors, cell types and
    delivery methods" (no counts), and "genomically stable"
    (no assay or aberration rate) cannot be checked from the
    note.  The Cloud-9 reading also restates ">50-fold" as
    "The 50-fold figure", dropping the inequality.
Clean: >30% complement, >50-fold percent/doubling conversions,
two-factor count, chronology as stated, and the framing (L2
lane, company-reported/not-peer-reviewed/in-vitro marking,
no-aging/no-therapy limit, interpretive marking,
marker-expression-is-not-an-assembly-index limit, attribution
and discovery-route separation).
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "reprogramming-protein-design-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "repo-layout" / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

HIT_PCT_FLOOR = 30.0
AA_DIFF_FLOOR = 100
N_KLF_WINNERS = 14
FOLD_FLOOR = 50.0
N_FACTORS = 2


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["GPT-4b micro", "scaled-down GPT-4o",
                  "two Yamanaka factors, SOX2 and KLF4",
                  "human fibroblast screens",
                  "over 30% of the model's RetroSOX suggestions",
                  "outperformed wild-type SOX2",
                  "more than 100 amino acids on average",
                  "14 RetroKLF variants beat the best "
                  "RetroSOX-screen cocktails",
                  "greater than 50-fold higher expression",
                  "late markers appearing days sooner",
                  "lower γ-H2AX signal",
                  "Research note — 2026-12-03"]:
            self.assertIn(s, t)

    def test_hit_rate_complement_is_an_inequality(self):
        # >30% outperformed => <70% did not; neither bound is
        # an equality, and the win margin is unstated (FLAG 1).
        self.assertEqual(100.0 - HIT_PCT_FLOOR, 70.0)
        self.assertGreater(HIT_PCT_FLOOR / (100.0 - HIT_PCT_FLOOR),
                           0.4285)
        t = note_text()
        self.assertIn("over 30%", t)
        self.assertNotRegex(t, r"(?<!over )(?<!>)\b30% of")

    def test_fold_conversions(self):
        # >50-fold = >4,900% increase over baseline, >5.64
        # doublings, >1.699 log10 units.  Clean arithmetic on
        # the stated floor; the true ratio is above all three.
        self.assertEqual((FOLD_FLOOR - 1) * 100, 4900.0)
        self.assertAlmostEqual(math.log2(FOLD_FLOOR), 5.6439,
                               places=4)
        self.assertAlmostEqual(math.log10(FOLD_FLOOR), 1.6990,
                               places=4)

    def test_fold_equal_split_toy(self):
        # Labelled toy (per-factor contributions NOT in the
        # note): if the two redesigned factors contributed
        # multiplicatively and equally, each would account for
        # sqrt(50) ~= 7.07-fold.  The note gives no SOX2-only
        # or KLF4-only fold, so synergy vs additivity is
        # undetermined from the note.
        self.assertAlmostEqual(math.sqrt(FOLD_FLOOR), 7.0711,
                               places=4)
        self.assertEqual(N_FACTORS, 2)
        t = note_text()
        self.assertIn("Combined, the engineered variants", t)
        self.assertNotRegex(t, r"(?:SOX2|KLF4)[^.]*\d+-fold")

    def test_fold_baseline_sensitivity_toy(self):
        # FLAG 1 / labelled toy: a 50-fold ratio is 50 units
        # over a baseline of 1, but only 0.5 units over a
        # baseline of 0.01 -- identical headline, 100x different
        # absolute gain.  Without the wild-type baseline value
        # (and which marker), >50-fold cannot be weighed.
        for baseline, gain in [(1.0, 49.0), (0.01, 0.49)]:
            self.assertAlmostEqual(
                baseline * FOLD_FLOOR - baseline, gain, places=10)
        t = note_text()
        self.assertIn("come without their denominators and "
                      "baselines", t)
        self.assertIn("are not stated here, and no uncertainty "
                      "is quoted", t)
        self.assertNotRegex(t, r"baseline (?:of|is|=)\s*\d")
        for s in ["mean fluorescence", "MFI", "percentage of "
                  "marker-positive", "flow cytometry"]:
            self.assertNotIn(s, t)

    def test_aa_divergence_needs_a_length_toy(self):
        # FLAG 2 / labelled toys (lengths NOT in the note):
        # >100 differing residues is >50% of a hypothetical
        # 200-residue protein but only >25% of a 400-residue
        # one.  The note states no length or identity %, so
        # fractional divergence is underdetermined.
        for length, frac_floor in [(200, 0.50), (300, 1 / 3),
                                   (400, 0.25)]:
            self.assertAlmostEqual(AA_DIFF_FLOOR / length,
                                   frac_floor, places=10)
        t = note_text()
        self.assertNotRegex(t, r"\d+\s*(?:amino acids long|"
                               r"residues long|% identity|"
                               r"percent identity)")
        self.assertNotIn("identity", t)

    def test_average_hides_distribution_toy(self):
        # FLAG 2 / labelled toy: averages above 100 arise both
        # from uniform deep edits [110, 110] and from one
        # extreme plus one shallow edit [201, 10] (mean 105.5).
        # The note gives no range/median, so "deep edits" for
        # every suggestion is not established by the average.
        self.assertGreater(sum([110, 110]) / 2, AA_DIFF_FLOOR)
        self.assertAlmostEqual(sum([201, 10]) / 2, 105.5)
        t = note_text()
        for s in ["median", "range of", "interquartile"]:
            self.assertNotIn(s, t)

    def test_denominator_ambiguity_toys(self):
        # FLAG 1 / labelled toys: ">30%" is consistent with
        # 4/13 (30.8%), 31/100, or 301/1000; "14 winners" is a
        # 70% hit rate if 20 were tested, 1.4% if 1,000 were.
        # The note states neither denominator, despite its own
        # reading praising screens "with denominators".
        self.assertGreater(4 / 13 * 100, HIT_PCT_FLOOR)
        self.assertAlmostEqual(N_KLF_WINNERS / 20, 0.70)
        self.assertAlmostEqual(N_KLF_WINNERS / 1000, 0.014)
        t = note_text()
        self.assertIn("with denominators and controls", t)
        self.assertNotRegex(
            t, r"(?:of|out of)\s+\d+\s+(?:suggestions|variants|"
               r"designs|candidates)")

    def test_binomial_uncertainty_toy(self):
        # FLAG 1 / labelled toy: at p=0.30 the binomial SE is
        # ~4.58 pp for N=100 and ~1.45 pp for N=1,000.  Without
        # N (or any uncertainty), ">30%" cannot be compared
        # against a rival design method's hit rate.
        p = HIT_PCT_FLOOR / 100.0
        for n, se_pp in [(100, 4.583), (1000, 1.449)]:
            self.assertAlmostEqual(
                math.sqrt(p * (1 - p) / n) * 100, se_pp, places=3)
        t = note_text()
        for s in ["confidence interval", "standard error",
                  "p-value", "p <", "±"]:
            self.assertNotIn(s, t)

    def test_chronology(self):
        # Source dated only "(2025)"; note and reading both
        # 2026-12-03, reel shared the same day.  The gap from
        # report to note is somewhere in 337-701 days -- the
        # note does not pin the report's month.
        note = datetime.date(2026, 12, 3)
        self.assertEqual((note - datetime.date(2025, 12, 31)).days,
                         337)
        self.assertEqual((note - datetime.date(2025, 1, 1)).days,
                         701)
        t = note_text()
        self.assertIn("OpenAI and Retro Bio (2025)", t)
        self.assertIn("read directly on 2026-12-03", t)
        self.assertIn("shared 2026-12-03", t)


class TestAbsences(unittest.TestCase):
    def test_secondary_claims_unquantified(self):
        # FLAG 3: every secondary claim lacks its number.
        t = note_text()
        # "days sooner": no day count anywhere.
        self.assertIn("days sooner", t)
        self.assertNotRegex(t, r"\d+\s*days?\s+(?:sooner|earlier)")
        # Lower gamma-H2AX: no magnitude, dose, or timepoint.
        self.assertIn("after doxorubicin stress", t)
        self.assertNotRegex(t, r"γ-H2AX[^.]*\d")
        self.assertNotRegex(t, r"\d+\s*(?:µM|μM|nM|mg|hours?|h)\b")
        # Replication: plural nouns, no counts.
        self.assertIn("replication reported across donors, cell "
                      "types and delivery methods", t)
        self.assertNotRegex(t, r"\d+\s+(?:donors|cell types|"
                               r"delivery methods)")
        # Genomic stability: no assay or aberration rate.
        self.assertIn("pluripotent and genomically stable", t)
        for s in ["karyotype", "sequencing depth", "aberration"]:
            self.assertNotIn(s, t)

    def test_only_three_quantitative_headlines(self):
        # The note's entire quantitative content is 30%, 100,
        # 14, 50-fold (plus dates and the two factors): 30% is
        # the only percentage in the note.
        t = note_text()
        self.assertEqual(set(re.findall(r"\d+(?:\.\d+)?%", t)),
                         {"30%"})
        # Restatement keeps the inequality.
        self.assertIn("greater than 50-fold", t)
        self.assertIn("The greater-than-50-fold figure is a "
                      "marker-expression ratio in vitro", t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_company_reported_marking(self):
        t = note_text()
        self.assertIn("Lane: L2 (company-reported, wet-lab "
                      "screened, not peer-reviewed)", t)
        self.assertIn("## The finding (company-reported)", t)
        self.assertIn("company research report, not a "
                      "peer-reviewed paper", t)
        self.assertIn("results are in vitro and "
                      "company-reported", t)
        self.assertIn("Not peer-reviewed.", t)

    def test_no_therapy_and_assembly_index_limits(self):
        t = note_text()
        self.assertIn("they do not show reversed human aging or "
                      "a therapy", t)
        self.assertIn("not a fifty-fold rejuvenation of a "
                      "person", t)
        self.assertIn("Marker expression is not an "
                      "assembly-index measurement, and this note "
                      "does not treat it as one", t)

    def test_interpretive_marking_and_attribution(self):
        t = note_text()
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("Cloud-9 Research Collective. Research note "
                      "prepared by Ari for Dean Bordode", t)
        self.assertIn("Findings are attributed to the OpenAI/"
                      "Retro Bio report as cited and are "
                      "company-reported", t)
        # Reel is discovery route only, not evidence.
        self.assertIn("The reel is the discovery route only; "
                      "claims above rest on the source cited", t)
        self.assertIn("@sanor_com", t)
        self.assertIn("Dfk2FowBDKj", t)


if __name__ == "__main__":
    unittest.main()
