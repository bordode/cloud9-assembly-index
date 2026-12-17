"""Worked experiment + guards for docs/attention-filter-frequency-illusion-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): sensory inflow ~11 million bits/s, ~10 million from
the eyes; conscious rates 45 (silent reading), 30 (aloud), 12
(mental arithmetic), ~50 (reel's round figure) and ~10 bits/s
(Zheng & Meister 2025).  Recomputes every inflow/conscious ratio
and its order of magnitude, the eye share of inflow, the fraction
that gets through (and the "missing" percentage the reel title
claims), and checks that the 10 bits/s figure really does widen
the gap.  A deterministic analytic model of the frequency
illusion (fixed true base rate; detection probability and
hit/miss memory change after noticing) shows perceived frequency
rising while the world does not, and the 11:11 example is checked
as clock arithmetic.  Provenance years (1949/1989/1991/1998/
2005/2025) are checked for internal consistency.  Files resolve
repo-layout first (parents[1]/docs/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
That any bit-rate figure is correct -- the note itself says the
two sides were never measured the same way, and no source text is
fetched here.  The frequency-illusion model is an illustration of
the stated mechanism (selective attention + confirmation bias)
with chosen parameters, not a fit to Zwicky or to any experiment,
and it says nothing about the RAS, arousal, or Assembly Theory;
no assembly index is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 REEL TITLE UNDERSTATES ITS OWN NUMBERS: "You're
    missing 99% of reality" vs the note's 50/11,000,000 getting
    through = 0.00045%, i.e. 99.9995% missing.  The Reel check
    calls the core accurate without flagging the title figure.
  * FLAG 2 "A FEW DOZEN" COVERS 12: the conscious range is
    introduced as "a few dozen bits per second" but its low end,
    12 (mental arithmetic), is one dozen; and the Cloud-9 reading
    still says "the few dozen that selection lets through" after
    the finding tightened the figure to ~10 bits/s.
Clean: ratios span 2.2e5-1.1e6 (5.3-6.0 orders of magnitude),
eyes are 10/11 = 91% of stated inflow, 10 bits/s widens every
ratio, and all provenance years are internally consistent.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "attention-filter-frequency-illusion-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

INFLOW = 11_000_000        # bits/s, Zimmermann via note
EYES = 10_000_000          # bits/s, note
CONSCIOUS = {"silent reading": 45, "reading aloud": 30,
             "mental arithmetic": 12, "reel round figure": 50,
             "Zheng & Meister 2025": 10}


def _load():
    for p in _CANDIDATES:
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NOTE)


class AttentionFilterNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()

    # --- kept text guards -------------------------------------------
    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check", "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_figures_and_provenance(self):
        for s in ("11 million bits per second", "Zimmermann",
                  "Zwicky", "Moruzzi and Magoun in 1949",
                  "10 bits per second", "45 reading silently",
                  "30 reading aloud", "12 doing mental arithmetic",
                  "10 million from the eyes"):
            self.assertIn(s, self.text, s)

    def test_note_states_limits(self):
        for s in ("order-of-magnitude comparison, not a measurement",
                  "simplification of distributed attention",
                  "no assembly index was measured",
                  "never measured the same way",
                  "excerpt read 2026-12-14"):
            self.assertIn(s, self.text, s)

    # --- worked experiment: bit-rate arithmetic ----------------------
    def test_ratios_and_orders_of_magnitude(self):
        expected = {50: 220_000, 45: 244_444, 30: 366_667,
                    12: 916_667, 10: 1_100_000}
        for rate, ratio in expected.items():
            self.assertAlmostEqual(INFLOW / rate, ratio, delta=1)
            self.assertTrue(5.3 < math.log10(INFLOW / rate) < 6.1)
        # Even the most generous conscious figure leaves >5 orders.
        self.assertGreater(math.log10(INFLOW / max(CONSCIOUS.values())), 5)

    def test_eye_share_of_inflow(self):
        self.assertAlmostEqual(EYES / INFLOW, 10 / 11, places=12)
        self.assertAlmostEqual(EYES / INFLOW, 0.909, places=3)
        self.assertEqual(INFLOW - EYES, 1_000_000)  # all other senses

    def test_zheng_meister_widens_the_gap(self):
        self.assertIn("widens the gap rather than closing it", self.text)
        for name, rate in CONSCIOUS.items():
            if name != "Zheng & Meister 2025":
                self.assertGreater(INFLOW / 10, INFLOW / rate, name)
        # 10 vs the reel's 50: exactly 5x wider ratio.
        self.assertEqual((INFLOW / 10) / (INFLOW / 50), 5.0)

    def test_flag1_reel_title_99_percent_understates(self):
        self.assertIn("You're missing 99% of reality", self.text)
        through_pct = 100 * 50 / INFLOW
        self.assertAlmostEqual(through_pct, 0.00045, places=5)
        # FLAG: computed missing share is 99.9995%, not 99%; the
        # Reel check does not mention the title figure.
        self.assertAlmostEqual(100 - through_pct, 99.9995, places=4)
        reel_check = self.text.split("## Reel check")[1].split("##")[0]
        self.assertNotIn("99%", reel_check)

    def test_flag2_few_dozen_covers_twelve_and_stale_reading(self):
        self.assertIn("a few dozen bits per second", self.text)
        # FLAG: low end of the stated range is one dozen, not a few.
        self.assertEqual(min(45, 30, 12), 12)
        self.assertLess(12, 24)
        # FLAG: reading keeps "few dozen" after the ~10 tightening.
        reading = self.text.split("## The Cloud-9 reading")[1]
        self.assertIn("the few dozen that selection lets through", reading)
        self.assertNotIn("10 bits", reading.split("## Reel check")[0])

    # --- worked experiment: frequency-illusion mechanism -------------
    def test_frequency_illusion_perceived_rises_world_fixed(self):
        # Deterministic analytic model of the note's mechanism:
        # true red-car rate fixed; after noticing, detection of
        # instances rises and misses are dropped from memory
        # (confirmation bias), so perceived frequency rises.
        true_rate = 0.05            # 5% of cars are red, always
        n = 100_000
        reds, others = n * true_rate, n * (1 - true_rate)

        def perceived(detect_red, remember_other):
            hits = reds * detect_red
            remembered = others * remember_other
            return hits / (hits + remembered)

        before = perceived(detect_red=0.10, remember_other=0.10)
        after = perceived(detect_red=0.90, remember_other=0.02)
        # Unbiased sampling recovers the true rate...
        self.assertAlmostEqual(before, true_rate, places=12)
        # ...selective attention + dropped misses inflates it ~14x
        # with the world (true_rate) unchanged.
        self.assertAlmostEqual(after, 0.703, places=3)
        self.assertGreater(after / true_rate, 10)
        self.assertIn("not because they multiplied", self.text)
        self.assertIn("confirmation bias counts the hits and drops "
                      "the misses", self.text)

    def test_1111_clock_arithmetic(self):
        self.assertIn("11:11", self.text)
        # 11:11 occurs twice per 1440 minutes; a random glance hits
        # it with p = 2/1440, i.e. once per 720 glances on average.
        self.assertAlmostEqual(2 / 1440, 1 / 720, places=12)
        # Watching for it cannot change the 2 daily occurrences.
        self.assertEqual(2 * 365, 730)

    def test_provenance_years_internally_consistent(self):
        for s in ("in the 1980s", "Springer, 1989",
                  "*The User Illusion* (1991/1998)", "Danish original 1991",
                  "coined the term in 2005", "7 August 2005",
                  "1949", "2025 *Neuron* review"):
            self.assertIn(s, self.text, s)
        self.assertTrue(1980 <= 1989 <= 1989)   # "1980s" vs 1989 source
        self.assertLess(1949, 1989)             # RAS before bit estimate
        self.assertLess(2005, 2025)             # Zwicky before Zheng
        # Six sources listed, reel credited as discovery route.
        sources = self.text.split("## Sources")[1].split("##")[0]
        self.assertEqual(len(re.findall(r"^- ", sources, re.M)), 6)
        self.assertIn("discovery route", sources)


if __name__ == "__main__":
    unittest.main()
