"""Worked experiments for Cloud-9 note #22:
docs/worldparticle-unified-simulation-signal.md
("WorldParticle: one particle architecture, six dynamics").

What this computes
------------------
Recomputations from the note's stated inputs: the six dynamics categories,
the prediction-then-correction step and its three corrector stages, the
roughly 50,000-particle cap on a single 80GB A100 (attention-matrix size at
full particle resolution, per-particle memory budget, quadratic scaling),
the 50 fs molecular timestep (steps per ps/ns/us), and the count of trained
parameter sets implied by "one parameter set per dynamics category".
Clearly-labelled worked toys illustrate the predictor/corrector split, the
super-token hierarchy's attention saving, and an assembly-depth proxy
against a shuffled-history null. Framing guards check the L2 lane, the
not-peer-reviewed marking, the stated limits, attribution, and the
interpretive marking of the Cloud-9 reading.

What this does NOT show
-----------------------
It does not run WorldParticle, verify any author-reported benchmark,
generalization, or rollout-stability claim, or reproduce the exact
50,000-particle memory cap (the note gives no head count, model dimension,
dtype, or activation budget -- see FLAG comments). The toys use invented
small inputs and show only that the described mechanisms behave as
described arithmetically; they are not evidence for a universal assembly
law, a shared physical theory, or an assembly-index detection -- exactly
the cautions the note itself states.
"""

import math
import random
import re
import unittest
from pathlib import Path

NOTE_NAME = "worldparticle-unified-simulation-signal.md"


def load_note():
    """Resolve note text: ../docs/<file> first, then ../sources/<file>."""
    here = Path(__file__).resolve().parent
    for candidate in (here.parent / "docs" / NOTE_NAME,
                      here.parent / "sources" / NOTE_NAME):
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    raise FileNotFoundError(
        f"{NOTE_NAME} not found via ../docs/ or ../sources/ relative to {here}")


NOTE = load_note()
LOWER = NOTE.lower()

CATEGORIES = ["cloth", "elastic solids", "Newtonian fluids",
              "non-Newtonian fluids", "granular materials",
              "molecular dynamics"]


class TestCountsFromStatedInputs(unittest.TestCase):
    def test_six_dynamics_categories(self):
        self.assertIn("six Lagrangian dynamics categories", NOTE)
        self.assertIn("six dynamics", NOTE.splitlines()[0])
        for cat in CATEGORIES:
            self.assertIn(cat, NOTE, cat)
        self.assertEqual(len(CATEGORIES), 6)
        # Newtonian vs non-Newtonian are two distinct categories, not one.
        self.assertNotEqual(CATEGORIES[2], CATEGORIES[3])

    def test_one_parameter_set_per_category_means_six_sets(self):
        # "trains one parameter set per dynamics category" x 6 categories
        # = 6 trained parameter sets, not 1 shared-weight model.
        self.assertIn("trains one parameter set per dynamics category", NOTE)
        self.assertEqual(1 * len(CATEGORIES), 6)
        self.assertIn("a single shared-weight model across all categories "
                      "remains future work", NOTE)
        self.assertIn("not a shared physical theory", NOTE)

    def test_prediction_then_correction_three_corrector_stages(self):
        self.assertIn("prediction, then correction", NOTE)
        stages = ["particle tokenizer", "super-token encoder",
                  "super-token decoder"]
        positions = [NOTE.index(s) for s in stages]
        self.assertEqual(positions, sorted(positions))  # stated order
        self.assertEqual(len(stages), 3)
        # Tokenizer covers three interaction kinds.
        for kind in ("particle-particle", "particle-boundary",
                     "topology-guided"):
            self.assertIn(kind, NOTE)

    def test_generalization_axes_and_downstream_uses(self):
        axes = ["unseen materials", "boundary configurations",
                "initial conditions", "external forces"]
        for axis in axes:
            self.assertIn(axis, NOTE)
        self.assertEqual(len(axes), 4)
        for use in ("interactive control", "inverse design",
                    "learning from real-world"):
            self.assertIn(use, NOTE)


class TestMemoryCapArithmetic(unittest.TestCase):
    # FLAG: the note states "roughly 50,000 particles on a single 80GB A100
    # GPU because the first encoder layer applies self-attention at full
    # particle resolution", but gives no head count, embedding dimension,
    # dtype, or activation/optimizer budget, so the exact cap cannot be
    # recomputed from stated inputs. Tests below check only the arithmetic
    # consequences of the stated 50,000 / 80GB figures and the quadratic
    # scaling that makes a cap of this order plausible; they do not
    # reproduce the cap itself.

    def test_attention_matrix_at_50000_particles(self):
        n = 50_000
        entries = n * n
        self.assertEqual(entries, 2_500_000_000)  # 2.5e9 pairwise entries
        # One materialized attention matrix, per head (dtype is a labelled
        # assumption -- not in the note):
        self.assertAlmostEqual(entries * 2 / 1e9, 5.0)   # fp16: 5.0 GB/head
        self.assertAlmostEqual(entries * 4 / 1e9, 10.0)  # fp32: 10.0 GB/head
        self.assertIn("roughly 50,000 particles on a single 80GB A100 GPU",
                      NOTE)
        self.assertIn("self-attention at full particle resolution", NOTE)

    def test_per_particle_memory_budget_and_quadratic_scaling(self):
        # 80 GB spread over 50,000 particles:
        self.assertAlmostEqual(80e9 / 50_000, 1.6e6)  # 1.6 MB per particle
        # Doubling N quadruples a full-resolution attention matrix, so the
        # cap is a hard wall, not a soft one (worked arithmetic):
        for n in (10_000, 25_000, 50_000):
            self.assertEqual((2 * n) ** 2, 4 * n * n)
        # At 100,000 particles one fp16 matrix alone is 20 GB/head; four
        # such heads would exhaust the whole 80GB before anything else.
        self.assertAlmostEqual((100_000 ** 2) * 2 / 1e9, 20.0)
        self.assertAlmostEqual(4 * 20.0, 80.0)

    def test_cap_inputs_absent_from_note(self):
        # Assert absence plainly: no denominators/inputs for the cap.
        for term in ("heads", "embedding dimension", "fp16", "fp32",
                     "batch size", "activation"):
            self.assertNotIn(term, LOWER, term)


class TestTimestepArithmetic(unittest.TestCase):
    def test_50fs_timestep_conversions(self):
        self.assertIn("50 fs timesteps", NOTE)
        dt_fs = 50.0
        self.assertEqual(1_000 / dt_fs, 20)        # steps per picosecond
        self.assertEqual(1_000_000 / dt_fs, 20_000)  # steps per nanosecond
        self.assertEqual(1e9 / dt_fs, 20_000_000)  # steps per microsecond
        # A million-step rollout at 50 fs covers only 50 ns of dynamics:
        self.assertAlmostEqual(1_000_000 * dt_fs / 1_000_000, 50.0)  # ns
        # FLAG: 50 fs appears only in the Sources summary of the project
        # page (molecular side-chain prediction); the note gives no rollout
        # length, error, or accuracy at that timestep, so no stability
        # claim can be recomputed from it.
        for term in ("rollout length", "rmse", "accuracy", "%"):
            self.assertNotIn(term, LOWER, term)


class TestWorkedToys(unittest.TestCase):
    def test_predictor_corrector_toy(self):
        # Worked toy (invented inputs, not from the note): one particle,
        # dt=0.1, external gravity g=-10, plus an inter-particle spring
        # pull a=+3 the predictor cannot see. Predictor advances under the
        # known external force only; the corrector must supply the
        # residual from the interaction.
        x0, v0, dt, g, a_int = 0.0, 0.0, 0.1, -10.0, 3.0
        x_pred = x0 + v0 * dt + 0.5 * g * dt ** 2
        x_true = x0 + v0 * dt + 0.5 * (g + a_int) * dt ** 2
        residual = x_true - x_pred
        self.assertAlmostEqual(x_pred, -0.05)
        self.assertAlmostEqual(residual, 0.015)
        self.assertAlmostEqual(x_pred + residual, x_true)
        # The predictor's miss is exactly the interaction term it omits,
        # matching the note's description.
        self.assertIn("captures externally driven motion but not "
                      "inter-particle interactions", NOTE)
        self.assertIn("predicts residual position and velocity updates", NOTE)

    def test_super_token_hierarchy_attention_saving_toy(self):
        # Worked toy: merge factor 4 per level (not stated in the note)
        # applied to the stated 50,000 particles.
        n0 = 50_000
        n1, n2 = n0 // 4, n0 // 16
        self.assertEqual((n1, n2), (12_500, 3_125))
        # Attention entries shrink by 16x then 256x vs full resolution:
        self.assertEqual(n0 ** 2 // n1 ** 2, 16)
        self.assertEqual(n0 ** 2 // n2 ** 2, 256)
        self.assertIn("hierarchically merges particle tokens", NOTE)
        self.assertIn("lifts the compact super-token set back to particle "
                      "resolution", NOTE)
        # FLAG: no merge factor, super-token count, or compression ratio
        # is stated in the note, so the real saving cannot be recomputed.
        for term in ("merge factor", "compression ratio", "super-tokens per"):
            self.assertNotIn(term, LOWER, term)

    def test_assembly_depth_proxy_vs_shuffled_null_toy(self):
        # Worked toy for the note's proposed (not performed) experiment:
        # a join history where each step joins the growing cluster to one
        # new particle gives dependency depth = number of joins; a
        # shuffled history (fixed seed) breaks the chain, so the proxy
        # must be compared against the null, as the note requires.
        joins = [(i, i + 1) for i in range(9)]  # chain of 10 particles

        def depth(history):
            level = {0: 0}
            best = 0
            for a, b in history:
                if a in level and b not in level:
                    level[b] = level[a] + 1
                    best = max(best, level[b])
            return best

        self.assertEqual(depth(joins), 9)
        shuffled = joins[:]
        random.Random(20261130).shuffle(shuffled)
        self.assertLess(depth(shuffled), 9)
        self.assertIn("compare against null or shuffled interaction "
                      "histories", NOTE)
        self.assertIn("Proposed Cloud-9 experiments, not results", NOTE)


class TestFramingGuards(unittest.TestCase):
    def test_lane_limits_and_interpretive_marking(self):
        self.assertIn("Lane: L2 (reported preprint result, author-reported "
                      "benchmarks)", NOTE)
        self.assertIn("not presented here as peer-reviewed", NOTE)
        self.assertIn("The Cloud-9 reading and proposed experiments are "
                      "interpretive", NOTE)
        self.assertIn("## The Cloud-9 reading (interpretive)", NOTE)
        self.assertIn("not as evidence for a universal assembly law", NOTE)
        self.assertIn("not an assembly-index detection", NOTE)
        self.assertIn("hypothesis to test rather than a result already "
                      "shown", NOTE)
        # Stated limits stay on the face of the note:
        self.assertIn("The limits are stated on the face of the work", NOTE)
        self.assertIn("temperature or strain history is also future work",
                      NOTE)

    def test_attribution_and_sources(self):
        self.assertIn("Wang, Caoliwen, et al. (2026)", NOTE)
        self.assertIn("arXiv:2605.15305", NOTE)
        self.assertIn("v4, 20 May 2026", NOTE)
        self.assertIn("Read directly 2026-11-30", NOTE)
        self.assertIn("Research note — 2026-11-30", NOTE)
        # Candidate framing credited as framing route only:
        self.assertIn("credited as the framing route only", NOTE)
        self.assertIn("Candidate brought by Dean Bordode; research note "
                      "prepared by Ari", NOTE)
        self.assertIn("Cloud-9 Research Collective", NOTE)
        # No benchmark numbers are quoted anywhere in the note, so no
        # performance claim is available to recompute (asserted plainly):
        self.assertIsNone(re.search(r"\d+(\.\d+)?\s*(%|x faster|fps)", NOTE))
        self.assertTrue(math.isfinite(50_000))  # stated cap is a count


if __name__ == "__main__":
    unittest.main(verbosity=2)
