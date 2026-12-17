"""Worked experiment for docs/othello-world-model-interpretability.md (#12).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: the 8x8 board arithmetic (64 squares; 3**64 ternary
black/white/empty labellings as an upper-bound state count, the
same count under mine/yours/empty); a standard-rules Othello toy
(initial position: 4 legal moves for the player to move, each
flipping exactly 1 disc; one edited disc making a move legal in
the edited board that was illegal in the original -- the shape of
the note's causal-editing claim, at toy scale); a per-square
encoding toy showing why black/white vs mine/yours matters (the
mine/yours label is an XOR-like product of colour and turn, so
colour alone caps at 50% on a balanced toy while the relative
encoding is exact by construction); a superposition toy (3 unit
concept vectors in 2 dimensions, pairwise dot -0.5); the SAE
scale arithmetic (~34M vs 16M features = 2.125x; 40B tokens /
16M latents = 2,500 tokens per latent; ~9% recovery = 91% missed,
9:91); the planning figure (~70% success, 30% complement, 7:3
odds, with hypothetical-denominator standard errors since the
note gives no trial count); and the chronology (Oct 2022 to
Feb 2026 = 40 months; prompt-to-draft 17 days, draft-to-index
3 days).  Plus framing guards: lane/limits on the face of the
note, attribution, and draft status.  Note resolves repo-layout
first (repo-layout/docs/<note>, or docs/<note> when this test is
staged inside repo-layout), then the sandbox sources/ fallback
(sources/docs/<note>, then sources/<note>).  Stdlib only,
deterministic, no network.

What this does NOT show
-----------------------
Anything about what Othello-GPT, Claude, or GPT-4 actually
represent internally.  The note states no probe accuracies, no
model sizes, no training-set sizes, and no denominators for its
two percentages, so none of the headline findings can be
recomputed from it; the toys here illustrate the *shape* of the
claims (board legality, relative encoding, superposition
geometry) with reference values stated, and are not evidence
about any real network.  No assembly index is measured; the
note itself claims no A_c score.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO PROBE / EDITING NUMBERS: no probe accuracy (linear
    or nonlinear), no causal-edit success rate, no game/move
    counts, no model or training-set size is stated for
    Othello-GPT or for Nanda et al.'s linear representation.
  * FLAG 2 SUPERPOSITION UNQUANTIFIED: "concepts outnumber
    neurons" with no concept count, neuron count, or dimension
    anywhere in the note.
  * FLAG 3 SAE SCALE PARTIAL: three Anthropic sizes but only the
    ~34M maximum is given (no scaling curve derivable); "small
    subset" and "more compute than training the model" carry no
    numbers; DeepMind's SAE probes "losing" carries no margin,
    metric, or task score; the Golden Gate clamping effect has
    no frequency or effect size.
  * FLAG 4 PERCENTAGES WITHOUT DENOMINATORS: ~9% (Feb 2026) and
    ~70% (planning) state no trial/feature counts, so no
    standard error or interval can be computed from the note.
  * FLAG 5 CHRONOLOGY / SOURCES GAPS: the caveat says findings
    "span 2022-2025", yet a February 2026 sanity check is
    reported in section 1; and Nanda et al., the DeepMind
    March 2025 result, and the February 2026 check all appear
    in the body but not in the Sources list.
Clean: 8x8 = 64; 34/16 = 2.125; 40B/16M = 2,500 tokens per
latent; 9% + 91% and 70% + 30% complements; arXiv:2210.13382's
2210 prefix matches the stated October 2022 date; the dated
sequence Oct 2022 < May 2024 < Jun 2024 < Mar 2025 < Feb 2026
< Oct/Nov 2026 is internally ordered.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "othello-world-model-interpretability.md"


def _load():
    # Repo-layout first, then sandbox sources/ fallback.  The
    # docs/<name> candidate covers staging this test inside
    # repo-layout/tests/, where _ROOT is repo-layout itself.
    for p in (_ROOT / "repo-layout" / "docs" / _NAME,
              _ROOT / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _legal_moves(board, player):
    """Toy standard-rules Othello legality.  board: 8x8 list of
    0 (empty) / +1 (black) / -1 (white).  Returns {square: flips}."""
    moves = {}
    for r in range(8):
        for c in range(8):
            if board[r][c] != 0:
                continue
            flips = []
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == dc == 0:
                        continue
                    line, rr, cc = [], r + dr, c + dc
                    while (0 <= rr < 8 and 0 <= cc < 8
                           and board[rr][cc] == -player):
                        line.append((rr, cc))
                        rr += dr
                        cc += dc
                    if (line and 0 <= rr < 8 and 0 <= cc < 8
                            and board[rr][cc] == player):
                        flips += line
            if flips:
                moves[(r, c)] = flips
    return moves


class OthelloWorldModelNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"internal (\d+)×(\d+) board", cls.text)
        assert m, "stated board size not found"
        cls.rows, cls.cols = (int(x) for x in m.groups())
        m = re.search(r"up to ~(\d+)M features", cls.text)
        assert m, "stated Anthropic SAE size not found"
        cls.anthropic_m = int(m.group(1))
        m = re.search(r"(\d+) million latents on GPT-4 over "
                      r"(\d+) billion tokens", cls.text)
        assert m, "stated OpenAI SAE size not found"
        cls.openai_m, cls.tokens_b = (int(x) for x in m.groups())
        m = re.search(r"recovering only ~(\d+)% of known true "
                      r"features", cls.text)
        assert m, "stated recovery percentage not found"
        cls.recovery_pct = int(m.group(1))
        m = re.search(r"about (\d+)% of the time", cls.text)
        assert m, "stated planning percentage not found"
        cls.plan_pct = int(m.group(1))

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections_and_lane(self):
        for section in ("## 1. The finding",
                        "## 2. Cloud-9 reading",
                        "## 3. Sources"):
            self.assertIn(section, self.text, section)
        # Lane/limits on the face of the note.
        self.assertIn("Interpretive only. No A_c score is claimed "
                      "here.", self.text)
        self.assertIn("this is a synthesis, not breaking news",
                      self.text)
        self.assertIn("far from full reverse-engineering", self.text)
        self.assertIn("existence proofs, not complete theories",
                      self.text)
        self.assertIn("measure before you moralize", self.text)
        self.assertIn("Magnifica Humanitas ¶98", self.text)
        self.assertIn("the unknown is shrinking case by case",
                      self.text)
        # Draft status, nothing filed.
        self.assertIn("Status: DRAFT candidate, November 14, 2026",
                      self.text)
        self.assertIn("not uploaded to Drive, nothing filed",
                      self.text)

    def test_attribution_present(self):
        for cite in ('"Emergent World Representations: Exploring a '
                     'Sequence Model Trained on a Synthetic Task," '
                     'October 2022, ICLR 2023, arXiv:2210.13382',
                     '"Toy Models of Superposition," Anthropic',
                     '"Scaling Monosemanticity" (Templeton et al., '
                     'May 2024)',
                     'SAEs on Claude 3 Sonnet in three sizes',
                     'Golden Gate Bridge feature (multilingual and '
                     'multimodal)',
                     '(Gao et al., June 2024, "Scaling and '
                     'Evaluating Sparse Autoencoders")',
                     '"Negative Results for SAEs on Downstream '
                     'Tasks"',
                     '"On the Biology of a Large Language Model"',
                     'Claude 3.5 Haiku',
                     'Instagram reel DfCgMirFQro (AI Unpacked, '
                     'October 28, 2026)'):
            self.assertIn(cite, self.text, cite)

    # --- worked experiment: board arithmetic ----------------------
    def test_board_state_counts(self):
        self.assertEqual((self.rows, self.cols), (8, 8))
        squares = self.rows * self.cols
        self.assertEqual(squares, 64)
        # Ternary labellings (empty/black/white, or equally
        # empty/mine/yours): 3**64 ~ 3.43e30.  This is an upper
        # bound on board states -- most labellings are unreachable
        # in legal play, and the note states no reachable-state
        # count, so none is asserted here.
        self.assertEqual(3 ** 64,
                         3433683820292512484657849089281)
        self.assertAlmostEqual(math.log10(3 ** 64), 30.536,
                               places=3)
        # Binary occupancy alone would be 2**64 ~ 1.84e19; colour
        # multiplies the labelling count by (3/2)**64 ~ 1.86e11.
        self.assertEqual(2 ** 64, 18446744073709551616)
        self.assertAlmostEqual((3 ** 64) / (2 ** 64), 1.862e11,
                               delta=1e8)
        # Mine/yours is a relabelling, not a compression: for a
        # fixed player to move it is a bijection on the 3 states
        # of each square (empty->empty, own colour->mine, other
        # colour->yours), so the count is unchanged; across the
        # two turns the occupied labels swap.
        for turn in (+1, -1):  # +1 black to move, -1 white
            mapping = {0: "empty", turn: "mine", -turn: "yours"}
            self.assertEqual(len(set(mapping.values())), 3)
        self.assertIn("mine/yours encoding (relative to the player "
                      "to move) rather than black/white", self.text)

    def test_toy_othello_legality_and_causal_edit_shape(self):
        # Toy, standard rules, reference values stated: initial
        # position (centre 2x2), black to move has exactly 4 legal
        # moves, each flipping exactly 1 disc; white likewise 4.
        board = [[0] * 8 for _ in range(8)]
        board[3][3], board[3][4] = -1, +1
        board[4][3], board[4][4] = +1, -1
        black = _legal_moves(board, +1)
        self.assertEqual(sorted(black),
                         [(2, 3), (3, 2), (4, 5), (5, 4)])
        self.assertTrue(all(len(f) == 1 for f in black.values()))
        self.assertEqual(sorted(_legal_moves(board, -1)),
                         [(2, 4), (3, 5), (4, 2), (5, 3)])
        # Playing (2,3) flips (3,3): discs go 4 -> 5, black 2 -> 4,
        # white 2 -> 1.  A full game places at most 64 - 4 = 60
        # further discs, so a move sequence has at most 60 moves
        # (passes aside) -- the sequence-only training input the
        # note describes is at most 60 symbols over 64 squares.
        board[2][3] = +1
        board[3][3] = +1
        flat = [v for row in board for v in row]
        self.assertEqual((flat.count(+1), flat.count(-1)), (4, 1))
        self.assertEqual(64 - 4, 60)
        # Edited-board shape: from the initial position, flipping
        # the single disc at (3,3) from white to black makes (5,5)
        # legal for black (it brackets (4,4)) although (5,5) was
        # illegal in the original -- legality follows the edited
        # board, which is the qualitative pattern the note reports
        # for the network.  Toy only; no network is tested here.
        orig = [[0] * 8 for _ in range(8)]
        orig[3][3], orig[3][4] = -1, +1
        orig[4][3], orig[4][4] = +1, -1
        edited = [row[:] for row in orig]
        edited[3][3] = +1
        self.assertNotIn((5, 5), _legal_moves(orig, +1))
        self.assertEqual(sorted(_legal_moves(edited, +1)),
                         [(4, 5), (5, 4), (5, 5)])
        self.assertEqual(_legal_moves(edited, +1)[(5, 5)], [(4, 4)])
        self.assertIn("playing moves legal in the edited board "
                      "even when illegal in the original", self.text)
        self.assertIn("trained only on legal Othello move sequences "
                      "— no board, no rules given", self.text)

    def test_toy_encoding_xor_colour_alone_caps_at_half(self):
        # Toy per-square logic, balanced reference set: colour
        # x in {+1 black, -1 white}, turn t in {+1, -1}; the
        # mine/yours label is y = x*t (mine iff the disc is the
        # mover's colour).  Any function of colour alone assigns
        # one prediction to both y values at each x, so its best
        # accuracy on the 4 balanced cases is exactly 2/4 = 50%;
        # the relative feature y itself is exact by construction.
        # This illustrates why the encoding choice can decide
        # whether a *linear* readout exists; it is not a probe
        # result and the note states no probe accuracies (FLAG 1).
        cases = [(x, t, x * t) for x in (+1, -1) for t in (+1, -1)]
        self.assertEqual(len(cases), 4)
        best_colour_only = 0
        for pred_black in (+1, -1):
            for pred_white in (+1, -1):
                pred = {+1: pred_black, -1: pred_white}
                hits = sum(pred[x] == y for x, _t, y in cases)
                best_colour_only = max(best_colour_only, hits)
        self.assertEqual(best_colour_only, 2)
        self.assertEqual(best_colour_only / len(cases), 0.5)
        # A linear readout of the product feature separates fully.
        self.assertTrue(all((x * t) == y for x, t, y in cases))
        self.assertIn("the original paper needed nonlinear probes "
                      "— linear probes failed", self.text)
        self.assertIn("Nanda et al. later found a linear "
                      "representation", self.text)

    # --- worked experiment: superposition toy ---------------------
    def test_toy_superposition_geometry_and_flag2(self):
        # Toy: 3 unit concept vectors in 2 dimensions at 0/120/240
        # degrees -- more concepts (3) than dimensions (2), the
        # note's "concepts outnumber neurons" shape.  Pairwise dot
        # products are exactly -0.5, so reading one concept off by
        # dot product picks up -0.5 interference from each other
        # active concept: superposition is possible but lossy.
        vecs = [(math.cos(math.radians(a)),
                 math.sin(math.radians(a)))
                for a in (0, 120, 240)]
        for i in range(3):
            self.assertAlmostEqual(
                vecs[i][0] ** 2 + vecs[i][1] ** 2, 1.0, places=12)
            for j in range(i + 1, 3):
                dot = vecs[i][0] * vecs[j][0] + vecs[i][1] * vecs[j][1]
                self.assertAlmostEqual(dot, -0.5, places=12)
        # Pigeonhole form: C concepts on N neurons with C > N
        # forces average sharing C/N > 1 (toy reference: 10
        # concepts, 4 neurons -> 2.5 concepts per neuron).
        self.assertEqual(10 / 4, 2.5)
        self.assertIn("Concepts outnumber neurons, so models pack "
                      "multiple concepts into shared dimensions",
                      self.text)
        # FLAG 2: no concept/neuron/dimension count is stated, so
        # the actual sharing ratio cannot be computed from the note.
        self.assertIsNone(re.search(r"\d[\d,]* (?:neurons|concepts|"
                                    r"dimensions)", self.text))

    # --- worked experiment: SAE scale -----------------------------
    def test_sae_scale_arithmetic_and_flag3(self):
        self.assertEqual((self.anthropic_m, self.openai_m,
                          self.tokens_b), (34, 16, 40))
        # ~34M vs 16M features: ratio 2.125x, difference 18M.
        # Different models and organisations, so this is scale
        # arithmetic only, not a like-for-like comparison -- the
        # note itself makes no such comparison.
        self.assertAlmostEqual(self.anthropic_m / self.openai_m,
                               2.125, places=12)
        self.assertEqual(self.anthropic_m - self.openai_m, 18)
        # 40 billion tokens / 16 million latents = 2,500 tokens
        # per latent (0.0004 latents per token; 400 per million
        # tokens).  A density, not a coverage claim.
        tokens, latents = self.tokens_b * 10 ** 9, self.openai_m * 10 ** 6
        self.assertEqual(tokens / latents, 2500.0)
        self.assertAlmostEqual(latents / tokens, 0.0004, places=12)
        self.assertEqual(latents / tokens * 10 ** 6, 400.0)
        # FLAG 3: "three sizes, up to ~34M" gives only the maximum
        # -- the other two sizes are absent, so no scaling relation
        # is derivable; "small subset", "more compute than training
        # the model", DeepMind probes "losing", and the Golden Gate
        # clamping effect all carry no numbers.
        self.assertIn("in three sizes, up to ~34M features",
                      self.text)
        self.assertEqual(len(re.findall(r"\d+M features", self.text)), 1)
        self.assertIn("the features found are a small subset",
                      self.text)
        self.assertIn("finding them all would take more compute "
                      "than training the model", self.text)
        self.assertIn("found SAE probes losing to simple linear "
                      "probes on a safety task", self.text)
        self.assertIn("deprioritised SAE research", self.text)
        self.assertIn("clamping it made Claude identify as the "
                      "bridge", self.text)
        self.assertNotIn("accuracy", self.text)

    def test_recovery_nine_percent_and_flag4(self):
        self.assertEqual(self.recovery_pct, 9)
        # Complement and odds: 91% missed; recovered:missed = 9:91
        # (~0.0989), i.e. ~10.1 missed per recovered feature.
        self.assertEqual(100 - self.recovery_pct, 91)
        self.assertAlmostEqual(9 / 91, 0.0989, places=4)
        self.assertAlmostEqual(91 / 9, 10.111, places=3)
        # Toy scaling of the stated rate (reference denominator
        # invented for illustration): per 1,000 known true
        # features, ~90 recovered and ~910 missed.
        self.assertEqual(1000 * self.recovery_pct // 100, 90)
        self.assertEqual(1000 - 90, 910)
        # FLAG 4: the note gives no feature count for the synthetic
        # setup, so the precision of "~9%" is unknown from it; at
        # a hypothetical n=1,000 the binomial SE would be 0.90 pp,
        # at n=100 it would be 2.86 pp -- neither is note data.
        self.assertAlmostEqual(math.sqrt(0.09 * 0.91 / 1000),
                               0.00905, places=5)
        self.assertAlmostEqual(math.sqrt(0.09 * 0.91 / 100),
                               0.0286, places=4)
        self.assertIn("A February 2026 sanity check found SAEs "
                      "recovering only ~9% of known true features "
                      "on a synthetic setup.", self.text)

    # --- worked experiment: planning figure -----------------------
    def test_planning_seventy_percent_and_flag4(self):
        self.assertEqual(self.plan_pct, 70)
        # Complement 30%; success:failure odds 7:3 ~ 2.333.
        self.assertEqual(100 - self.plan_pct, 30)
        self.assertAlmostEqual(70 / 30, 2.3333, places=4)
        # FLAG 4 (again): no trial count is stated, so no interval
        # around "about 70%" can be computed from the note.  The
        # sensitivity is large: hypothetical binomial SEs are
        # 14.49 pp at n=10, 4.58 pp at n=100, 1.45 pp at n=1,000
        # (95% half-widths 28.40 / 8.98 / 2.84 pp).  Illustrations
        # only -- none of these n values is in the note.
        for n, se, half in ((10, 0.14491, 0.28403),
                            (100, 0.04583, 0.08982),
                            (1000, 0.01449, 0.02840)):
            got = math.sqrt(0.7 * 0.3 / n)
            self.assertAlmostEqual(got, se, places=5)
            self.assertAlmostEqual(1.96 * got, half, places=5)
        self.assertIsNone(re.search(r"\d+ (?:trials|couplets|"
                                    r"prompts|attempts)", self.text))
        # The qualitative planning examples as stated.
        for phrase in ('activates "rabbit"/"habit" candidate rhyme '
                       'features on the newline token before writing '
                       'line 2 of a couplet',
                       'Suppressing the "rabbit" features made the '
                       'model end the line with "habit" instead',
                       'injecting "green" steered the line to end '
                       'with green',
                       'The team set out expecting no planning and '
                       'found the opposite'):
            self.assertIn(phrase, self.text, phrase)

    # --- flags 1 and 5: missing numbers, chronology, sources ------
    def test_flag1_no_probe_or_model_numbers(self):
        # FLAG 1: the Othello-GPT / Nanda claims carry no accuracy,
        # rate, count, or size figures at all -- the note's only
        # two percentages are the SAE ~9% and planning ~70%.
        self.assertEqual(self.text.count("%"), 2)
        for absent in ("accuracy", "parameters", "training games",
                       "legal-move rate", "win rate"):
            self.assertNotIn(absent, self.text, absent)
        self.assertIsNone(re.search(r"\d[\d,]* (?:games|moves|"
                                    r"sequences|layers)", self.text))

    def test_chronology_and_flag5_span_and_sources(self):
        # Dated sequence as stated, in months since Oct 2022:
        # Li Oct 2022 (0) < Templeton May 2024 (19) < Gao Jun 2024
        # (20) < DeepMind / Anthropic Mar 2025 (29) < Feb 2026
        # sanity check (40) < reel Oct 2026 < draft Nov 2026.
        def months(y, m):
            return (y - 2022) * 12 + (m - 10)
        self.assertEqual(months(2022, 10), 0)
        self.assertEqual(months(2024, 5), 19)
        self.assertEqual(months(2024, 6), 20)
        self.assertEqual(months(2025, 3), 29)
        self.assertEqual(months(2026, 2), 40)
        self.assertLess(months(2024, 5), months(2024, 6))
        self.assertLess(months(2025, 3), months(2026, 2))
        # Adjacent gaps: May->Jun 2024 is 1 month; Jun 2024 ->
        # Mar 2025 is 9; Mar 2025 -> Feb 2026 is 11.
        self.assertEqual(months(2024, 6) - months(2024, 5), 1)
        self.assertEqual(months(2025, 3) - months(2024, 6), 9)
        self.assertEqual(months(2026, 2) - months(2025, 3), 11)
        # arXiv:2210.13382's 2210 prefix encodes Oct 2022, matching
        # the stated date; ICLR 2023 follows it.
        self.assertIn("arXiv:2210.13382", self.text)
        self.assertEqual((22, 10), (2022 % 100, 10))
        # Prompt -> draft -> index: Oct 28 to Nov 14, 2026 is
        # 17 days; Nov 14 to Nov 17 is 3 days.
        self.assertEqual((date(2026, 11, 14)
                          - date(2026, 10, 28)).days, 17)
        self.assertEqual((date(2026, 11, 17)
                          - date(2026, 11, 14)).days, 3)
        self.assertIn("added to research-notes.json November 17, "
                      "2026", self.text)
        # FLAG 5a: caveat says findings "span 2022–2025" but the
        # February 2026 sanity check is reported above it, so the
        # span as written excludes a finding the note includes.
        self.assertIn("These findings span 2022–2025", self.text)
        self.assertIn("February 2026 sanity check", self.text)
        self.assertGreater(months(2026, 2), months(2025, 12))
        # FLAG 5b: Nanda et al., DeepMind, and the Feb 2026 check
        # are in the body but absent from the Sources list, which
        # carries exactly the five cited works plus the prompt.
        sources = self.text.split("## 3. Sources", 1)[1]
        for absent in ("Nanda", "DeepMind", "February 2026",
                       "sanity check"):
            self.assertNotIn(absent, sources, absent)
        self.assertEqual(sources.count("\n- "), 6)
        for present in ("Li et al.", "Elhage et al.",
                        "Templeton et al.", "Gao et al.",
                        "March 27, 2025", "DfCgMirFQro"):
            self.assertIn(present, sources, present)


if __name__ == "__main__":
    unittest.main()
