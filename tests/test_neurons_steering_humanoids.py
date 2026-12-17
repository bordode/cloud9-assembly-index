"""Worked experiment for docs/neurons-steering-humanoids.md (note 11).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: Iris 2D-vs-spheroid decoding accuracy and latency
arithmetic (error rates 6% vs 9%, odds ratio, latency ratios
8.3-13.3x, and a clearly-labelled serial-decision-rate toy);
viability-window ratios under stated reference readings of the
note's vague "a few days"; Brainobot grasping-accuracy arithmetic
(72% -> 94% = +22 pp, error rate 28% -> 6%, a 78.6% error
reduction, odds ratio 6.09), the K252a 62-64% band against both
the 72% start and the 94% end, the 5-second decision cycle as a
rate and against the Iris latencies, and n=5 organoids over three
experiments; a denominator-sensitivity toy showing why the
percentages cannot carry confidence intervals without trial
counts; and chronology (Sep 15 preprint -> Nov 13 press/reel ->
Nov 14 draft -> Nov 17 index).  Plus framing guards: press /
preprint lanes, the two-94%-are-different-measures caveat,
remote-tissue and organoid-terminology caveats, ethics-quote
attribution, and "Interpretive only / No A_c score".  Note
resolves repo-layout first (docs/<note> beside tests/, or
repo-layout/docs/ from the batch root), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about whether living neurons steer either robot well,
or anything about consciousness, sentience, or suffering.  The
note gives no trial counts, means, variances, or confidence
intervals for any percentage, so no accuracy figure can be
recomputed or given an uncertainty from the note; the binomial
standard errors below use invented denominators, labelled as
such, only to show what is missing.  The serial-rate toy assumes
zero overhead and back-to-back decisions, which no system here
is claimed to do.  No assembly index is measured.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO DENOMINATORS ANYWHERE: "nearly 500 simulations"
    is the only count near the Iris accuracies and is not stated
    to be the decoding-trial denominator (nor split 2D vs
    spheroid); Brainobot gives n=5 organoids / three experiments
    but no grasp trials or epochs.  Every % is a bare "up to" /
    endpoint figure with no mean, spread, or CI.
  * FLAG 2 VAGUE VIABILITY CONTRAST: "100+ days" vs "only a few
    days" fixes no ratio -- at reference readings of "a few" as
    2/3/5/7 days the lower-bound ratio is >50x/>33x/>20x/>14x.
    The Swiss spheroid company is also unnamed.
  * FLAG 3 UNQUANTIFIED EFFECTS: tetrodotoxin "drastically
    degraded" accuracy (no number), aging grew lag and drifted
    "temperament" (no lag-vs-age numbers), and social-cue
    behaviour ("she will cool") has no metric at all.
  * FLAG 4 K252a BAND SITS BELOW THE STATED START: learning
    "froze" at 62-64%, which is 8-10 pp BELOW the 72% grasping
    start and 30-32 pp below the 94% end.  The note gives no
    K252a-group baseline, so "froze" (vs declined / started
    lower) cannot be checked from the note alone.
  * FLAG 5 STATUS LINE vs REPO PRESENCE: the note, fetched from
    repo master, still calls itself "DRAFT candidate ... not
    uploaded to Drive, nothing filed" (Nov 14/17, 2026).  That
    may mean Drive-filing only, but as written the status is
    stale/ambiguous for a file living in the repo.
Clean: the two 94% figures are explicitly kept apart as
different measures; 72->94 arithmetic is internally coherent;
Sep 15 < Nov 13 < Nov 14 < Nov 17 chronology is coherent; press
vs preprint lanes, n=5, remote-incubator, and 2D-vs-organoid
caveats are all on the face of the note.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "neurons-steering-humanoids.md"


def _load():
    for p in (_ROOT / "docs" / _NAME,
              _ROOT / "repo-layout" / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / "docs" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


class NeuronsSteeringHumanoidsNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"up to (\d+)% accuracy within (\d+)–(\d+) ms; "
                      r"spheroids reached up to (\d+)% with delays "
                      r"up to two seconds", cls.text)
        assert m, "Iris accuracy/latency figures not found"
        (cls.iris2d_acc, cls.lat_lo, cls.lat_hi,
         cls.sph_acc) = (int(x) for x in m.groups())
        m = re.search(r"Grasping accuracy rose from (\d+)% to (\d+)%",
                      cls.text)
        assert m, "Brainobot grasping figures not found"
        cls.grasp_lo, cls.grasp_hi = (int(x) for x in m.groups())
        m = re.search(r"froze learning at (\d+)–(\d+)%", cls.text)
        assert m, "K252a band not found"
        cls.k_lo, cls.k_hi = (int(x) for x in m.groups())

    # --- framing guards -------------------------------------------
    def test_sections_and_interpretive_lane(self):
        for section in ("## 1. The finding",
                        "## 2. Cloud-9 reading", "## 3. Sources"):
            self.assertIn(section, self.text, section)
        self.assertIn("Interpretive only. No A_c score is claimed "
                      "here; no measurement of assembly complexity "
                      "has been run on these systems.", self.text)
        self.assertIn("precautionary strand", self.text)
        self.assertIn("wetware, not just weights", self.text)

    def test_caveats_on_face(self):
        for caveat in (
                "The Iris report is press (The Scientist)",
                "venue and DOI could not be confirmed",
                "Brainobot is a preprint, not peer-reviewed",
                "n=5 organoids from three independent experiments",
                "different measures (neural decoding accuracy vs "
                "grasping-task accuracy) and must not be merged",
                "tissue stays remote in an incubator; nothing is "
                "implanted in the robot",
                "strictly, only the Swiss 3D spheroids are "
                "organoid-like; the Australian platform is flat "
                "2D cultures"):
            self.assertIn(caveat, self.text, caveat)

    def test_attribution_and_systems_kept_distinct(self):
        # Iris: iPSC neurons, Cortical Labs 2D + Swiss spheroids.
        self.assertIn("Jan Liphardt, a Stanford bioengineer and "
                      "founder of OpenMind", self.text)
        self.assertIn("induced pluripotent stem cells", self.text)
        self.assertIn("flat 2D cultures from Cortical Labs "
                      "(Australia)", self.text)
        self.assertIn("3D spheroids from a company in Switzerland",
                      self.text)
        # Brainobot: H9 hESC organoid, different cell source/line.
        self.assertIn("Cai et al. (Feng Guo group, Indiana "
                      "University Bloomington", self.text)
        self.assertIn("3-month-old cortical organoid grown from "
                      "the H9 human embryonic stem cell line",
                      self.text)
        self.assertIn("MaxOne microelectrode array", self.text)
        self.assertIn("ROBOTIS Premium humanoid", self.text)
        self.assertIn("Bluetooth link", self.text)
        # Ethics quotes stay attributed, incl. non-involved Potter.
        self.assertIn("no consciousness or sentience questions "
                      "arise for such simple cultures", self.text)
        self.assertIn("Brett Kagan (Cortical Labs CEO): no "
                      "evidence these systems can experience "
                      "anything", self.text)
        self.assertIn("Steve Potter (Georgia Tech, not involved)",
                      self.text)
        self.assertIn("donor consent for the iPSCs was fulfilled",
                      self.text)
        self.assertIn("a very humble first step", self.text)
        # FLAG 2 (part): the Swiss company is never named.
        self.assertEqual(self.text.count("Switzerland"), 1)
        self.assertIn("a company in Switzerland", self.text)

    def test_sources_and_chronology(self):
        self.assertIn("bioRxiv 2026.09.09.750426, posted "
                      "September 15, 2026", self.text)
        self.assertIn("The Scientist, \"Lab-Grown Human Neurons "
                      "Power a Humanoid Robot,\" November 13, 2026",
                      self.text)
        self.assertIn("https://www.the-scientist.com/lab-grown-"
                      "human-neurons-power-a-humanoid-robot-75267",
                      self.text)
        self.assertIn("Instagram reel Dfs5OALJOBC (Giga Qian, "
                      "November 13, 2026)", self.text)
        self.assertIn("Status: DRAFT candidate, November 14, 2026 "
                      "— added to research-notes.json November 17, "
                      "2026", self.text)
        preprint = date(2026, 9, 15)
        press = date(2026, 11, 13)
        draft = date(2026, 11, 14)
        indexed = date(2026, 11, 17)
        self.assertLess(preprint, press)
        self.assertLess(press, draft)
        self.assertLess(draft, indexed)
        self.assertEqual((press - preprint).days, 59)
        self.assertEqual((draft - press).days, 1)   # reel same day
        self.assertEqual((indexed - press).days, 4)
        # FLAG 5: status still says nothing filed, in a repo file.
        self.assertIn("not uploaded to Drive, nothing filed",
                      self.text)

    # --- worked experiment: Iris accuracy / latency ---------------
    def test_iris_accuracy_and_latency_arithmetic(self):
        self.assertEqual((self.iris2d_acc, self.lat_lo, self.lat_hi,
                          self.sph_acc), (94, 150, 240, 91))
        # Error rates 6% vs 9%: 3 pp apart, spheroid error 1.5x.
        self.assertEqual(100 - self.iris2d_acc, 6)
        self.assertEqual(100 - self.sph_acc, 9)
        self.assertEqual(self.iris2d_acc - self.sph_acc, 3)
        self.assertAlmostEqual(9 / 6, 1.5, places=12)
        # Odds 15.67 vs 10.11; odds ratio 1.549.
        self.assertAlmostEqual(94 / 6, 15.667, places=3)
        self.assertAlmostEqual(91 / 9, 10.111, places=3)
        self.assertAlmostEqual((94 / 6) / (91 / 9), 1.549, places=3)
        # Latency band 150-240 ms: width 90 ms, max/min 1.6x,
        # midpoint 195 ms.  Spheroid delay up to 2,000 ms is
        # 8.33x the band top, 13.33x the band bottom, 10.26x mid.
        self.assertEqual(self.lat_hi - self.lat_lo, 90)
        self.assertAlmostEqual(self.lat_hi / self.lat_lo, 1.6,
                               places=12)
        self.assertEqual((self.lat_lo + self.lat_hi) / 2, 195.0)
        self.assertAlmostEqual(2000 / self.lat_hi, 8.333, places=3)
        self.assertAlmostEqual(2000 / self.lat_lo, 13.333, places=3)
        self.assertAlmostEqual(2000 / 195, 10.256, places=3)
        # Both accuracies are maxima ("up to"), not means.
        self.assertEqual(self.text.count("up to 94%"), 1)
        self.assertEqual(self.text.count("up to 91%"), 1)
        self.assertIn("Fresh 2D cultures decoded", self.text)

    def test_toy_serial_decision_rates(self):
        # TOY, reference values stated: IF decisions ran serially
        # back-to-back with zero overhead (not claimed anywhere),
        # 150/240 ms -> 6.67/4.17 decisions/s (24,000/15,000 per
        # hour); a 2 s spheroid delay -> 0.5/s (1,800/hr); the
        # Brainobot 5 s cycle -> 0.2/s (720/hr, 12/min).  A cycle
        # time and a decoding latency are different quantities;
        # the ratios only scale the stated numbers.
        self.assertAlmostEqual(1 / 0.150, 6.667, places=3)
        self.assertAlmostEqual(1 / 0.240, 4.167, places=3)
        self.assertEqual(3600 / 0.150, 24000)
        self.assertEqual(3600 / 0.240, 15000)
        self.assertEqual(1 / 2.0, 0.5)
        self.assertEqual(3600 / 2.0, 1800)
        self.assertIn("5-second decision cycle", self.text)
        self.assertEqual(60 / 5, 12)
        self.assertEqual(3600 / 5, 720)
        self.assertAlmostEqual(5 / 0.240, 20.833, places=3)
        self.assertAlmostEqual(5 / 0.150, 33.333, places=3)
        self.assertEqual(5 / 2.0, 2.5)

    def test_flag1_no_denominators_and_toy_binomial_sensitivity(self):
        self.assertIn("Nearly 500 simulations were run.", self.text)
        # FLAG 1: no trial counts, epoch counts, means, spreads,
        # CIs, or p-values for any percentage in the note.
        for absent in ("confidence interval", "p =", "p<", "p <",
                       "standard deviation", "standard error",
                       "trials", "±"):
            self.assertNotIn(absent, self.text, absent)
        self.assertIn("across training epochs", self.text)
        self.assertNotRegex(self.text, r"\d+ (training )?epochs")
        # TOY denominators (invented; NOT note data): binomial SE
        # for 94% is 3.36 pp at n=50, 2.37 pp at n=100, 1.06 pp
        # at n=500 -- so even the 3 pp 94-vs-91 gap's meaning
        # depends entirely on a denominator the note never gives,
        # and "nearly 500 simulations" must not be borrowed as it.
        for n, se_pp in ((50, 3.359), (100, 2.375), (500, 1.062)):
            self.assertAlmostEqual(
                100 * math.sqrt(0.94 * 0.06 / n), se_pp, places=3)
        for n, se_pp in ((50, 4.047), (100, 2.862), (500, 1.280)):
            self.assertAlmostEqual(
                100 * math.sqrt(0.91 * 0.09 / n), se_pp, places=3)

    def test_flag2_viability_ratio_unfixed(self):
        self.assertIn("The 2D cultures stay viable 100+ days; the "
                      "spheroids only a few days.", self.text)
        # FLAG 2: lower-bound ratio at reference readings of
        # "a few" -- the note itself fixes none of these.
        for few, ratio in ((2, 50.0), (3, 33.333), (5, 20.0),
                           (7, 14.286)):
            self.assertAlmostEqual(100 / few, ratio, places=3)
        # Brainobot organoid age (3 months ~ 90 days, reference
        # conversion) is the same order as the 2D viability floor.
        self.assertAlmostEqual(90 / 100, 0.9, places=12)

    def test_flag3_unquantified_effects(self):
        # FLAG 3: each effect is asserted with no number attached.
        self.assertIn("tetrodotoxin (which blocks spiking) "
                      "drastically degraded accuracy", self.text)
        self.assertIn("K252a (which blocks activity-dependent "
                      "plasticity)", self.text)
        self.assertIn("As the cultures aged, Iris's lag grew and "
                      "her temperament drifted", self.text)
        self.assertIn("sometimes they get it wrong, sometimes "
                      "they die", self.text)
        self.assertIn("an engaged person holds her attention, and "
                      "when ignored \"she will cool.\"", self.text)
        # No aged-culture latency figure exists to set against
        # the fresh 150-240 ms band: ms appears exactly once.
        self.assertEqual(self.text.count(" ms"), 1)

    # --- worked experiment: Brainobot -----------------------------
    def test_brainobot_grasping_arithmetic(self):
        self.assertEqual((self.grasp_lo, self.grasp_hi), (72, 94))
        # +22 pp; +30.6% relative; error 28% -> 6% (-22 pp, a
        # 78.6% relative error reduction, error ratio 4.67x).
        self.assertEqual(self.grasp_hi - self.grasp_lo, 22)
        self.assertAlmostEqual(22 / 72, 0.3056, places=4)
        self.assertEqual((100 - self.grasp_lo, 100 - self.grasp_hi),
                         (28, 6))
        self.assertAlmostEqual(22 / 28, 0.7857, places=4)
        self.assertAlmostEqual(28 / 6, 4.667, places=3)
        # Odds 2.571 -> 15.667; odds ratio 6.093.
        self.assertAlmostEqual(72 / 28, 2.571, places=3)
        self.assertAlmostEqual((94 / 6) / (72 / 28), 6.093, places=3)
        # The endpoint 94 numerically equals Iris 2D decoding 94;
        # the note itself forbids merging the two measures.
        self.assertEqual(self.grasp_hi, self.iris2d_acc)
        self.assertIn("must not be merged", self.text)
        # n=5 over three experiments: mean 1.67 organoids per
        # experiment (distribution unstated); one organoid is
        # 20% of the total n.
        self.assertAlmostEqual(5 / 3, 1.667, places=3)
        self.assertAlmostEqual(1 / 5, 0.20, places=12)

    def test_flag4_k252a_band_below_start(self):
        self.assertEqual((self.k_lo, self.k_hi), (62, 64))
        # Band width 2 pp, midpoint 63%.
        self.assertEqual(self.k_hi - self.k_lo, 2)
        self.assertEqual((self.k_lo + self.k_hi) / 2, 63.0)
        # FLAG 4: 8-10 pp below the 72% start, 30-32 pp below
        # the 94% control end; no K252a baseline is stated, so
        # "froze learning" cannot be verified as freeze-vs-fall.
        self.assertEqual((self.grasp_lo - self.k_hi,
                          self.grasp_lo - self.k_lo), (8, 10))
        self.assertEqual((self.grasp_hi - self.k_hi,
                          self.grasp_hi - self.k_lo), (30, 32))
        self.assertIn("while controls climbed", self.text)
        self.assertNotIn("K252a group started", self.text)
        self.assertNotIn("baseline", self.text)


if __name__ == "__main__":
    unittest.main()
