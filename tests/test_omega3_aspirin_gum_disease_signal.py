"""Worked experiment for docs/omega3-aspirin-gum-disease-signal.md (note 10).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: the regimen arithmetic (3 g/day omega-3 for six
months -> ~540-552 g total depending on how "six months" is
counted in days; antibiotics three times daily for 14 days = 42
doses; the 14-day antibiotic course is ~7.7% as long as the
~182.5-day omega-3/aspirin course, which runs ~13x longer);
the sample-size floor ("more than 100" patients in four groups
-> at least 101 total, averaging >25 per group if balanced) and
what that floor implies for precision -- at a clearly
hypothetical binary outcome rate of 50% with 25/arm, a two-arm
difference carries a 95% CI half-width of ~27.7 percentage
points, and for a continuous outcome ~0.55 SD, which is the
arithmetic behind treating "very similarly" cautiously at this
stated size; the Aug 12 -> Oct 14, 2026 chronology (63 days);
and a toy exponential-decay model (invented rate constants,
labelled as invented) showing how a fast "killing" route and a
slower "resolution" route can look identical at a late endpoint
while differing twofold early -- endpoint timing, which the
note does not state, decides what "parity" means.  Plus framing
guards: lane/limit caveats on the face of the note, attribution,
and the adjunct-not-replacement qualification.  Note resolves
repo-layout first (repo-layout/docs/, then docs/ beside tests/
in the filed layout), then the sandbox sources/ fallback
(sources/docs/, then sources/).  Stdlib only, deterministic,
no network.

What this does NOT show
-----------------------
Anything about whether aspirin plus omega-3 actually matches
antibiotics in severe periodontitis.  The note states no outcome
values at all -- no pocket-depth or attachment-level change, no
effect size, confidence interval, p-value, or non-inferiority
margin -- so "improved as well as" / "very similarly" cannot be
recomputed from it; the precision figures use a hypothetical
50% outcome rate and the minimum group size the stated floor
allows, not trial data.  The decay toy assumes the two-route
picture it illustrates (its rate constants are not in the note
and not measured here), so it shows the Cloud-9 reading is
coherent, not that it is the mechanism.  No assembly index is
measured, and no count of "paths back" is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 PARITY CLAIM HAS NO NUMBERS: the title ("matches"),
    "improved as well as", "very similarly", and "outcome
    parity" rest on no stated endpoint, arm-level result,
    difference, CI, p-value, or equivalence/non-inferiority
    margin.  Absence of a stated difference is not a stated
    equivalence test.  The claim rests entirely on the cited
    press summary, as the note's verify-before-citing caveat
    admits.
  * FLAG 2 FOURTH GROUP NEVER DESCRIBED: "randomized to four
    groups; all received scaling, and the adjunct arms received
    antibiotics ..., aspirin plus omega-3, or both" enumerates
    only three adjunct arms.  The fourth is presumably
    scaling alone, but the note never says so, and no per-arm
    sizes are given, so ">100" cannot be split.
  * FLAG 3 DOSES INCOMPLETE: aspirin is only "low-dose" (no mg),
    the antibiotic is unnamed with no dose (only 3x/day x 14
    days = 42 doses), and the omega-3's EPA/DHA composition is
    unstated; "six months" is not pinned to days (540 g at
    30 d/month vs 547.5 g at half of 365 d vs 543-552 g over
    calendar half-years).  The regimen cannot be reproduced
    exactly from the note.
  * FLAG 4 "GENTLER" IS UNQUANTIFIED: no adverse-event,
    tolerability, dropout, or safety figures appear for any
    arm, so the gentler-route framing is interpretive, not a
    stated trial result.  Likewise "the paths back can be
    counted" is asserted with no count beyond the two named
    routes (three adjunct strategies counting "both").
Clean: 3 x 14 = 42 antibiotic doses; 3 g/day over ~182.5 days
= 547.5 g; >100 over four groups averages >25/group; Aug 12,
2026 press < 2026-10-14 note (63 days); the adjunct/scaling
qualification and single-trial, press-summary caveats are on
the face of the note.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "omega3-aspirin-gum-disease-signal.md"
_WORDS = {"three": 3, "four": 4, "six": 6}


def _load():
    for p in (_ROOT / "repo-layout" / "docs" / _NAME,
              _ROOT / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


class Omega3AspirinGumDiseaseNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"(three) grams of omega-3 supplements daily "
                      r"for (six) months", cls.text)
        assert m, "stated omega-3 regimen not found"
        cls.omega_g_day = _WORDS[m.group(1)]
        cls.months = _WORDS[m.group(2)]
        m = re.search(r"antibiotics \((three) times daily for "
                      r"(\d+) days\)", cls.text)
        assert m, "stated antibiotic regimen not found"
        cls.abx_per_day = _WORDS[m.group(1)]
        cls.abx_days = int(m.group(2))
        m = re.search(r"More than (\d+) patients were randomized "
                      r"to (four) groups", cls.text)
        assert m, "stated sample size / groups not found"
        cls.n_floor = int(m.group(1))
        cls.groups = _WORDS[m.group(2)]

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

    def test_note_states_caveats_and_attribution(self):
        for caveat in ("summarized from HealthDay press coverage, "
                       "not the paper",
                       "all arms included scaling, so this is an "
                       "adjunct comparison, not a replacement for "
                       "cleaning",
                       "a single trial",
                       "possible treatment option"):
            self.assertIn(caveat, self.text, caveat)
        # Attribution as stated.
        for who in ("Nidia Castro dos Santos",
                    "Albert Einstein Israelite Hospital, São Paulo, "
                    "Brazil",
                    "Journal of Periodontology",
                    "HealthDay via Drugs.com, Aug 2026",
                    "Dennis Thompson"):
            self.assertIn(who, self.text, who)
        self.assertIn("2026 randomized trial", self.text)
        self.assertIn("severe periodontitis", self.text)

    def test_chronology_coherent(self):
        self.assertIn("Aug 12, 2026", self.text)
        self.assertIn("Research note — 2026-10-14", self.text)
        press = date(2026, 8, 12)
        note = date(2026, 10, 14)
        self.assertLess(press, note)
        self.assertEqual((note - press).days, 63)

    # --- worked experiment: regimen arithmetic --------------------
    def test_omega3_total_and_flag3_six_months_unpinned(self):
        self.assertEqual((self.omega_g_day, self.months), (3, 6))
        # FLAG 3 (duration part): "six months" in days is not
        # stated.  30 d/month -> 180 d -> 540 g; half of a 365-day
        # year -> 182.5 d -> 547.5 g; calendar half-years run
        # 181-184 d -> 543-552 g.  Spread is ~2%, small but real:
        # the note does not determine one total.
        self.assertEqual(3 * 180, 540)
        self.assertEqual(3 * 182.5, 547.5)
        self.assertEqual((3 * 181, 3 * 184), (543, 552))
        self.assertAlmostEqual(552 / 540 - 1, 0.0222, places=4)
        # ~0.55 kg of omega-3 over the course, at the midpoint.
        self.assertAlmostEqual(547.5 / 1000, 0.5475, places=4)

    def test_antibiotic_doses_and_course_length_ratio(self):
        self.assertEqual((self.abx_per_day, self.abx_days), (3, 14))
        self.assertEqual(self.abx_per_day * self.abx_days, 42)
        # The antibiotic course is 14 of ~182.5 days = 7.67% of
        # the omega-3/aspirin course; the latter runs ~13.0x
        # longer.  "Matches" therefore compares a 2-week adjunct
        # against a ~6-month one -- stated, but worth surfacing.
        self.assertAlmostEqual(14 / 182.5, 0.0767, places=4)
        self.assertAlmostEqual(182.5 / 14, 13.04, places=2)

    def test_flag3_doses_incomplete(self):
        # FLAG 3: aspirin dose, antibiotic identity/dose, and
        # omega-3 composition never appear -- no mg figure, no
        # EPA/DHA, anywhere in the note.
        self.assertIn("low-dose aspirin", self.text)
        for absent in ("mg", "EPA", "DHA", "amoxicillin",
                       "metronidazole", "capsule"):
            self.assertNotIn(absent, self.text, absent)

    # --- worked experiment: sample-size floor / precision ---------
    def test_sample_floor_and_flag2_fourth_group(self):
        self.assertEqual((self.n_floor, self.groups), (100, 4))
        # "More than 100" -> at least 101 patients; averaged over
        # four groups that is >25/group (25.25 at the minimum),
        # IF allocation were balanced -- which is not stated.
        self.assertEqual(101 / 4, 25.25)
        self.assertGreater(101 / 4, 25)
        # FLAG 2: only three adjunct arms are enumerated; the
        # fourth group is never described (scaling-alone and
        # placebo readings are both absent), and no per-arm n
        # appears.
        self.assertIn("antibiotics (three times daily for 14 "
                      "days), aspirin plus omega-3, or both",
                      self.text)
        for absent in ("scaling alone", "scaling only", "placebo",
                       "per arm", "per group"):
            self.assertNotIn(absent, self.text, absent)
        # Route count: two named routes, three adjunct strategies
        # counting the combined arm.
        self.assertIn("Two routes to the same fixed point",
                      self.text)

    def test_precision_at_stated_floor_hypothetical(self):
        # Hypothetical illustration (NOT trial data): binary
        # outcome at p=50% (max variance), n=25/arm -- the floor
        # the note's ">100 in four groups" allows.  SE of a
        # two-arm difference = sqrt(2*p(1-p)/n) = 0.1414, so a
        # 95% CI spans +/-27.7 percentage points; "very similarly"
        # at this size cannot rule out large differences.  Even
        # doubling to 50/arm leaves +/-19.6 pp.
        for n, half in ((25, 0.2772), (26, 0.2718), (50, 0.1960)):
            se = math.sqrt(2 * 0.5 * 0.5 / n)
            self.assertAlmostEqual(1.96 * se, half, places=4)
        # Continuous outcome, same floor: SE = sqrt(2/25) =
        # 0.2828 SD, 95% CI half-width 0.554 SD.
        self.assertAlmostEqual(math.sqrt(2 / 25), 0.2828, places=4)
        self.assertAlmostEqual(1.96 * math.sqrt(2 / 25), 0.5544,
                               places=4)

    # --- flag 1 / flag 4: parity and gentleness unquantified ------
    def test_flag1_no_outcome_numbers_in_note(self):
        for claim in ("resolving inflammation matches killing "
                      "bacteria",
                      "improved as well as the antibiotics arm",
                      '"very similarly,"',
                      "The outcome parity is the interesting part"):
            self.assertIn(claim, self.text, claim)
        # FLAG 1: none of the quantities needed to check parity
        # is stated -- no endpoint values, CI, p-value, margin,
        # or percentage anywhere.
        for absent in ("confidence interval", "p =", "p<", "p <",
                       "%", "non-inferior", "noninferior",
                       "equivalence", "pocket depth",
                       "attachment level", "bleeding"):
            self.assertNotIn(absent, self.text, absent)

    def test_flag4_gentler_and_counted_paths_unquantified(self):
        self.assertIn("the gentler one borrows the system's own "
                      "machinery", self.text)
        self.assertIn("the paths back can be counted", self.text)
        # FLAG 4: no safety/tolerability figures, and no count of
        # paths beyond the two named routes.
        for absent in ("adverse", "side effect", "dropout",
                       "tolerab", "safety"):
            self.assertNotIn(absent, self.text, absent)

    # --- toy: two decay routes, one late endpoint -----------------
    def test_toy_two_routes_parity_depends_on_endpoint_timing(self):
        # Illustrative only: residual disease/inflammation decays
        # as exp(-k t).  Invented reference values (not in the
        # note): k_kill = 0.10/day, k_resolve = 0.05/day, combined
        # arm additive k = 0.15/day.  Time to 10% residual is
        # ln(10)/k: 23.0 d (kill), 46.1 d (resolve), 15.4 d
        # (both) -- the slower route takes exactly 2x as long.
        k_kill, k_res = 0.10, 0.05
        self.assertAlmostEqual(math.log(10) / k_kill, 23.03,
                               places=2)
        self.assertAlmostEqual(math.log(10) / k_res, 46.05,
                               places=2)
        self.assertAlmostEqual(math.log(10) / (k_kill + k_res),
                               15.35, places=2)
        # At day 14 (end of the stated antibiotic course) the
        # routes differ twofold: 24.7% vs 49.7% residual.
        self.assertAlmostEqual(math.exp(-k_kill * 14), 0.2466,
                               places=4)
        self.assertAlmostEqual(math.exp(-k_res * 14), 0.4966,
                               places=4)
        self.assertAlmostEqual(
            math.exp(-k_res * 14) / math.exp(-k_kill * 14),
            2.014, places=3)
        # At ~182.5 days (end of the stated omega-3 course) both
        # are ~0 (1.2e-8 vs 1.1e-4): indistinguishable -- parity
        # at a late endpoint is compatible with very different
        # trajectories, and the note states no assessment
        # timepoint or timecourse to discriminate.
        self.assertLess(math.exp(-k_kill * 182.5), 1e-7)
        self.assertAlmostEqual(math.exp(-k_res * 182.5), 0.000109,
                               places=6)
        self.assertNotIn("follow-up", self.text)
        self.assertNotIn("endpoint", self.text)


if __name__ == "__main__":
    unittest.main()
