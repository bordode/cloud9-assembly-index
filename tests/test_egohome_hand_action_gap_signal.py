"""Worked experiment + guards for docs/egohome-hand-action-gap-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): 137 clips, ~2 hours, 417,912 hand boxes, ~12,000
temporal segments of which 3,351 are sub-second, 116 annotation
minutes per video minute, subtask scores 79 vs 80, hand-action
scores 42 vs 50, costs ~$9 vs ~$76 per video hour, hand-caption
PSD 0.830 (>=1 s segments) dropping to 0.560 (<0.5 s) at 4 fps,
ten configurations / eight beating the subtask oracle / two of
nine beating the hand-action oracle.  Recomputes per-clip,
per-second and per-segment densities, the implied frame rate if
both hands are boxed every frame, total annotation effort, score
gaps, cost ratio, PSD drop, oracle fractions, and what 4 fps
sampling can resolve.  A small Dice / permissible-subsegment
experiment reproduces the note's "sweeping the stairs" example:
a strict segment scorer gives a split answer zero where a
union-Dice (PSD-style) scorer gives it full credit.  Files
resolve repo-layout first (parents[1]/docs/), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network --
the old live-arXiv HEAD test is dropped for that reason; the
arXiv ID/URL remain text-guarded.

What this does NOT show
-----------------------
That EgoHome's numbers are correct -- only the abstract was read
for the note, the benchmark is the authors' own, and nothing is
fetched here.  The Dice experiment is a toy reconstruction of
the PSD idea from the note's description, not the paper's metric
implementation.  Nothing about robot learning or Assembly
Theory; no assembly index is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 SEGMENT ARITHMETIC NEEDS OVERLAP THE NOTE NEVER
    STATES: ~12,000 segments over ~2 h gives a 0.6 s mean, yet
    only 3,351 (28%) are sub-second, so the other 8,649 each
    last >=1 s and segment durations alone sum to >=2.40 h --
    more than the whole corpus.  The figures cohere only if
    segments overlap (e.g. per-hand plus subtask layers), which
    the note does not say; "about" on both inputs cannot close
    a 20% gap on its own.
  * FLAG 2 TENTH-OF-A-SECOND GRAIN vs 4 FPS: the Cloud-9 reading
    puts the assembly grain at "the tenth-of-a-second hand
    movement", but the only frame rate stated (4 fps, for the
    PSD result) samples every 0.25 s and cannot resolve 0.1 s
    movement; the dataset's native rate is never stated (the
    box density implies ~29 fps if both hands are boxed per
    frame -- see test).
Clean: 417,912 is indeed "over 400,000", PSD drop is 0.270
(32.5% relative), cost ratio 8.4x, no model above 50 with
Astra exactly at 50, oracle fractions 8/10 and 2/9.
"""

import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "egohome-hand-action-gap-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]
ARXIV_URL = "https://arxiv.org/abs/2612.08218"

CLIPS, HOURS = 137, 2.0
BOXES, SEGMENTS, SUBSECOND = 417_912, 12_000, 3_351
SECONDS = HOURS * 3600


def _load():
    for p in _CANDIDATES:
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NOTE)


def _dice(a, b):
    """Dice over sets of unit time cells."""
    return 2 * len(a & b) / (len(a) + len(b))


class EgoHomeNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()

    # --- kept text guards -------------------------------------------
    def test_note_has_arxiv_id_and_date(self):
        self.assertIn("arXiv:2612.08218", self.text)
        self.assertIn("December 4, 2026", self.text)
        self.assertIn(ARXIV_URL, self.text)

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check", "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_hand_action_gap(self):
        for s in ("417,912", "3,351", "no tested model scores above 50",
                  "0.830", "0.560", "137 clips", "116 minutes"):
            self.assertIn(s, self.text, s)

    def test_note_states_limits(self):
        for s in ("unrefereed preprint", "abstract was read directly",
                  "full paper was not read",
                  "No assembly index was measured",
                  "authors' own evaluation"):
            self.assertIn(s, self.text, s)

    # --- worked experiment: dataset densities ------------------------
    def test_dataset_densities(self):
        self.assertGreater(BOXES, 400_000)          # "over 400,000"
        self.assertAlmostEqual(SECONDS / CLIPS, 52.6, places=1)  # s/clip
        self.assertAlmostEqual(BOXES / CLIPS, 3050.5, places=1)
        self.assertAlmostEqual(BOXES / SECONDS, 58.0, places=1)  # boxes/s
        self.assertAlmostEqual(SEGMENTS / CLIPS, 87.6, places=1)
        self.assertAlmostEqual(SUBSECOND / SEGMENTS, 0.279, places=3)
        # Four synchronized annotation types, as listed.
        for kind in ("subtask segments", "hand bounding boxes",
                     "per-hand actions", "per-hand captions"):
            self.assertIn(kind, self.text, kind)

    def test_implied_frame_rate_from_box_density(self):
        # If both hands are boxed in every frame, boxes/s / 2 is
        # the frame rate: ~29 fps, consistent with ~30 fps capture
        # over "about 2 hours" (asserted as a range, inputs are
        # approximate).
        implied_fps = BOXES / SECONDS / 2
        self.assertAlmostEqual(implied_fps, 29.0, places=1)
        self.assertTrue(25 < implied_fps < 35)

    def test_flag1_segment_durations_exceed_corpus_without_overlap(self):
        mean_segment = SECONDS / SEGMENTS
        self.assertAlmostEqual(mean_segment, 0.6, places=12)
        # FLAG: 8,649 segments last >=1 s each, so durations sum
        # to >=8,649 s = 2.40 h > the ~2 h corpus.  A partition
        # is impossible; overlap is required but unstated.
        min_total_s = (SEGMENTS - SUBSECOND) * 1.0
        self.assertEqual(min_total_s, 8649)
        self.assertGreater(min_total_s, SECONDS)
        self.assertAlmostEqual(min_total_s / 3600, 2.40, places=2)
        self.assertNotIn("overlap", self.text.casefold())

    def test_annotation_effort_total(self):
        # 116 min per video minute over ~120 video minutes.
        total_min = 116 * HOURS * 60
        self.assertEqual(total_min, 13_920)
        self.assertEqual(total_min / 60, 232)       # hours
        self.assertEqual(total_min / 60 / 8, 29)    # 8-hour days
        self.assertIn("116 minutes of human work", self.text)

    # --- worked experiment: scores, cost, oracles --------------------
    def test_score_gaps(self):
        # Subtask near-parity, hand-action gap, within-model drops.
        self.assertEqual(80 - 79, 1)
        self.assertEqual(50 - 42, 8)
        self.assertEqual(79 - 42, 37)               # Perceptron drop
        self.assertAlmostEqual(37 / 79, 0.468, places=3)
        self.assertEqual(80 - 50, 30)               # Astra drop
        self.assertAlmostEqual(30 / 80, 0.375, places=12)
        # "No tested model scores above 50" -- Astra sits exactly at it.
        self.assertEqual(max(42, 50), 50)
        self.assertIn("scores 79 out of 100", self.text)

    def test_cost_ratio_and_corpus_cost(self):
        self.assertAlmostEqual(76 / 9, 8.44, places=2)
        self.assertAlmostEqual(1 - 9 / 76, 0.882, places=3)  # saving
        self.assertEqual(9 * HOURS, 18)    # $ to annotate the corpus
        self.assertEqual(76 * HOURS, 152)
        self.assertIn("$9 per hour of video against roughly $76", self.text)

    def test_oracle_fractions_and_config_arithmetic(self):
        self.assertAlmostEqual(8 / 10, 0.8, places=12)   # subtask oracle
        self.assertAlmostEqual(2 / 9, 0.222, places=3)   # hand oracle
        self.assertEqual(10 - 9, 1)  # one config: no hand annotations
        for s in ("ten configurations", "eight beat the whole-clip",
                  "nine configurations", "only two beat the hand-action"):
            self.assertIn(s, self.text, s)

    # --- worked experiment: PSD --------------------------------------
    def test_psd_drop_arithmetic(self):
        self.assertAlmostEqual(0.830 - 0.560, 0.270, places=12)
        self.assertAlmostEqual((0.830 - 0.560) / 0.830, 0.325, places=3)
        self.assertAlmostEqual(0.560 / 0.830, 0.675, places=3)
        self.assertIn("4 frames per second", self.text)

    def test_psd_toy_split_answer_strict_zero_union_full(self):
        # Note's example, in 1-second cells: reference "sweeping
        # the stairs" = cells 0-9; prediction splits it in two.
        reference = [set(range(0, 10))]
        split = [set(range(0, 5)), set(range(5, 10))]
        # Strict exact-segment scorer: no predicted segment equals
        # the reference, so the split answer scores zero.
        strict = sum(1 for p in split if p in reference) / len(reference)
        self.assertEqual(strict, 0)
        # PSD-style union Dice: same covered time, full credit.
        union = set().union(*split)
        self.assertEqual(_dice(reference[0], union), 1.0)
        # Partial overlap is graded, not binary: covering half the
        # reference with no excess gives Dice 2*5/(10+5) = 0.667.
        self.assertAlmostEqual(_dice(reference[0], set(range(5))),
                               2 / 3, places=12)
        self.assertIn("permissible subsegment Dice (PSD)", self.text)
        self.assertIn("sweeping the stairs", self.text)

    def test_flag2_tenth_second_grain_vs_4fps_sampling(self):
        frame_interval = 1 / 4
        self.assertEqual(frame_interval, 0.25)
        # A <0.5 s segment spans <2 frames; <1 s spans <4 frames --
        # the sampling reason brief segments score worse.
        # Any duration strictly under 0.5 s spans <2 intervals.
        self.assertLess(0.49 / frame_interval, 2)
        self.assertLess(0.99 / frame_interval, 4)
        # FLAG: reading's 0.1 s grain is below the 0.25 s sampling
        # interval of the only frame rate the note states.
        self.assertIn("tenth-of-a-second hand movement", self.text)
        self.assertLess(0.1, frame_interval)


if __name__ == "__main__":
    unittest.main()
