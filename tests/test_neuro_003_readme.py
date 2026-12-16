"""Worked experiment for docs/SUBHALO_README_NEURO_003.md.

What this computes
------------------
Checks the quantitative claims in the README (C9-2026-NEURO-003,
single-neuron deep computation, Aizenbud et al. 2026, PNAS) by
reimplementing the claimed computations from their stated inputs where
that is feasible in pure Python, and by internal-consistency /
score-arithmetic checks where the underlying data are external:

* the point-neuron substrate the README says is insufficient,
  f(sum_i w_i x_i): an exact proof-by-contradiction that no linear
  threshold unit computes XOR, an enumeration showing a 2-input
  threshold unit realises 14 of the 16 Boolean functions (missing
  exactly XOR and XNOR), and a two-dendritic-subunit unit that
  computes XOR exactly -- the minimal worked instance of the
  README's "non-linear dendritic processing trees" claim;
* clustered-vs-distributed input: identical total synaptic input
  gives identical point-neuron output but different output once each
  dendritic branch applies its own threshold nonlinearity first
  (the NMDA-spike mechanism the paper models);
* the Functional Complexity Index arithmetic from the paper the
  README cites (Aizenbud et al., PNAS 123(28):e2533168123, 2026):
  FCI = log10(1000*(1-AUC)) / log10(1000*(1-0.9)), its endpoints
  (AUC 0.999 -> 0, AUC 0.9 -> 1), monotonicity, a hand-computed ROC
  AUC feeding it, and inversion of the paper's printed FCI values
  (exemplar human/rat L2/3: 0.4294 / 0.1877; species means over
  12 + 12 models: 0.3803 / 0.2244) back to the AUCs they imply;
* counts and cross-checks inside the README itself: Layer 1,
  A_c 0.92, clusters 1/3/6/8, the 4-row human-vs-rat table, the
  8 tags, the ingest date, and the one file it references.

The README is read repo-layout first (../docs/... relative to this
file, i.e. tests/ at the repo root) with fallback to the fetched
copy under ../sources/neuro-003/.

What this does NOT show
-----------------------
Anything about real human or rat neurons.  The XOR / subunit /
clustered-input experiments are toy reimplementations of the
*computational* claim (a point neuron cannot, a branched nonlinear
unit can); they use no morphology, no NMDA kinetics, and no
recordings.  The FCI numbers, TCN architecture, R^2 values, and
synapse-count thresholds asserted below are the paper's printed
values, hard-coded with their source: reproducing them would need
the paper's 24 biophysical compartmental models and its trained
temporal convolutional networks, none of which are in this repo.
The README's A_c = 0.92 has no derivation, inputs, or formula
anywhere in the file, so only its non-identity with the paper's
FCI/AUC numbers can be checked.  The consciousness / integrated
information (Phi) / artificial-selfhood implications state no
quantity at all and are untestable as written; they are flagged,
not asserted.
"""

import itertools
import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README in <repo>/docs/.
# Sandbox fallback: fetched copy under ../sources/neuro-003/.
_CANDIDATE_PATHS = [
    _HERE.parent / "docs" / "SUBHALO_README_NEURO_003.md",
    _HERE.parent / "sources" / "neuro-003" / "SUBHALO_README_NEURO_003.md",
]


def load_readme():
    for path in _CANDIDATE_PATHS:
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "SUBHALO_README_NEURO_003.md not found under: %s"
        % ", ".join(str(p) for p in _CANDIDATE_PATHS))


def fci(auc):
    """Paper Eq. 1: FCI = log10(1000*(1-AUC)) / log10(1000*(1-0.9))."""
    return math.log10(1000.0 * (1.0 - auc)) / math.log10(1000.0 * 0.1)


def auc_from_fci(value):
    """Inverse of Eq. 1 (denominator log10(100) = 2)."""
    return 1.0 - 10.0 ** (2.0 * value) / 1000.0


POINTS = [(0, 0), (0, 1), (1, 0), (1, 1)]
XOR = (0, 1, 1, 0)
XNOR = (1, 0, 0, 1)


class TestNeuro003Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_readme()

    # -- headline / identity -------------------------------------------

    def test_headline_fields(self):
        self.assertIn("C9-2026-NEURO-003: Single-Neuron Deep Computation",
                      self.readme)
        self.assertIn("Aizenbud et al. (2026)", self.readme)
        self.assertIn("*PNAS*", self.readme)
        self.assertIn('"Dendritic morphology and synaptic nonlinearities '
                      'enhance functional complexity in human cortical '
                      'neurons"', self.readme)
        self.assertIn("**Layer:** 1 (Established Physics / Biology)",
                      self.readme)
        self.assertIn("**A_c:** 0.92", self.readme)
        self.assertIn("**Clusters:** 1, 3, 6, 8", self.readme)
        self.assertIn("**Ingested:** 2026-08-13", self.readme)
        # Four clusters declared; the Implications section discusses
        # only three of them (6, 8, 1) -- cluster 3 is never named
        # or explained anywhere in the file.
        clusters = [int(n) for n in
                    re.search(r"\*\*Clusters:\*\* ([\d, ]+)",
                              self.readme).group(1).split(",")]
        self.assertEqual(clusters, [1, 3, 6, 8])
        implications = self.readme.split("C9 Implications")[1]
        discussed = sorted(int(n) for n in
                           re.findall(r"Cluster (\d+) \(", implications))
        self.assertEqual(discussed, [1, 6, 8])
        self.assertNotIn("Cluster 3", self.readme)

    def test_tags(self):
        tags = re.findall(r"`([A-Za-z0-9_]+)`",
                          self.readme.split("Tags")[1])
        self.assertEqual(tags, ["dendritic_computation", "single_neuron",
                                "FCI", "human_cortex", "NMDA",
                                "neuromorphic", "integrated_information",
                                "emergence_of_ai_i"])
        self.assertEqual(len(tags), 8)

    def test_ac_score_has_no_derivation_and_matches_nothing(self):
        # FLAG (underivable score): A_c = 0.92 is the README's only
        # score and no formula, inputs, or component scores appear
        # anywhere in the file, so it cannot be recomputed.  It is
        # also not any number from the paper it cites: the FCI
        # values are 0.4294/0.1877 (exemplars) and 0.3803/0.2244
        # (species means), and read as an FCI, 0.92 would imply a
        # twin-network AUC of 0.9308 -- far worse than the AUCs the
        # paper's FCIs imply (0.9928 human exemplar, see below).
        numbers = re.findall(r"\d+\.\d+", self.readme)
        self.assertEqual(numbers, ["0.92"])
        for paper_value in (0.4294, 0.1877, 0.3803, 0.2244):
            self.assertNotAlmostEqual(0.92, paper_value, places=2)
        self.assertAlmostEqual(auc_from_fci(0.92), 0.930817, places=6)
        self.assertNotIn("formula", self.readme.lower())
        self.assertNotIn("AUC", self.readme)

    # -- point neuron vs dendritic subunits (worked substrate) ----------

    def test_point_neuron_formula_as_stated(self):
        # The README states the point-neuron model twice: once in
        # unicode subscripts, once as f(sum wx) in Cluster 1.
        self.assertIn("f(∑ᵢ wᵢ xᵢ)", self.readme)
        self.assertIn("`f(∑wx)`", self.readme)
        self.assertIn("formally insufficient", self.readme)

    def test_point_neuron_cannot_compute_xor(self):
        # Exact proof: a threshold unit firing iff w1*x1 + w2*x2 >= t
        # computes XOR only if 0 < t (input 00 off), w1 >= t (10 on),
        # w2 >= t (01 on), and w1 + w2 < t (11 off).  Adding the two
        # "on" inequalities gives w1 + w2 >= 2t, which with
        # w1 + w2 < t forces t < 0, contradicting 0 < t.  Checked
        # symbolically here as the sign of each derived bound.
        # (w1 + w2) - 2t >= 0 and t - (w1 + w2) > 0  =>  -t > 0,
        # contradicting t > 0.  No weights exist; enumeration below
        # corroborates on a grid.
        # Enumeration over a weight/bias grid corroborates: every
        # realisable 2-input threshold function is found, XOR/XNOR
        # are not among them (the proof above shows no off-grid
        # weights help either).
        grid = [i / 2 for i in range(-4, 5)]
        realised = set()
        for w1, w2, b in itertools.product(grid, repeat=3):
            realised.add(tuple(
                1 if w1 * x + w2 * y + b > 0 else 0 for x, y in POINTS))
        self.assertEqual(len(realised), 14)
        all_functions = set(itertools.product([0, 1], repeat=4))
        self.assertEqual(all_functions - realised, {XOR, XNOR})

    def test_dendritic_subunits_compute_xor_exactly(self):
        # The README's claimed remedy in miniature: two branch
        # subunits, each applying its own nonlinearity to its local
        # input before the soma sums them.  h1 fires only for
        # (1, 0), h2 only for (0, 1); the soma output is XOR.
        def subunit(a, b):
            return max(0.0, a - b)  # branch-local ReLU nonlinearity

        outputs = tuple(
            int(subunit(x, y) + subunit(y, x) >= 1) for x, y in POINTS)
        self.assertEqual(outputs, XOR)
        # Same with threshold (NMDA-spike-like) subunits instead of
        # ReLU: branch fires iff its local weighted sum crosses 0.5.
        def branch(x, y):
            return 1 if x - y > 0.5 else 0

        outputs = tuple(
            int(branch(x, y) + branch(y, x) >= 1) for x, y in POINTS)
        self.assertEqual(outputs, XOR)

    def test_two_subunits_realise_all_16_boolean_functions(self):
        # Depth in one unit, quantified: a point neuron gets 14/16
        # two-input Boolean functions; adding one hidden layer of
        # two threshold subunits (the dendritic tree) gets all 16.
        grid = [-2, -1, 0, 1, 2]
        biases = [i / 2 for i in range(-4, 5)]
        hidden_patterns = {
            tuple(1 if w1 * x + w2 * y + b > 0 else 0
                  for x, y in POINTS)
            for w1, w2 in itertools.product(grid, repeat=2)
            for b in biases}
        self.assertEqual(len(hidden_patterns), 14)
        realised = set()
        for h1, h2 in itertools.product(hidden_patterns, repeat=2):
            for a, c in itertools.product(grid, repeat=2):
                for b in biases:
                    realised.add(tuple(
                        1 if a * h1[i] + c * h2[i] + b > 0 else 0
                        for i in range(4)))
        self.assertEqual(len(realised), 16)
        self.assertIn(XOR, realised)
        self.assertIn(XNOR, realised)

    def test_clustered_vs_distributed_input(self):
        # Same total input, different spatial arrangement -- the
        # paper's core mechanism.  Four unit synapses: all on one
        # branch (clustered) vs two per branch (distributed).
        # A point neuron sees only the total, so it cannot tell
        # them apart; branch-threshold subunits can.
        def point_neuron(branches):
            return sum(sum(branch) for branch in branches)

        def dendritic(branches, branch_threshold=3):
            # NMDA-spike-like: a branch contributes supralinearly
            # only once its local input crosses threshold.
            return sum(s + (2 if s >= branch_threshold else 0)
                       for s in (sum(b) for b in branches))

        clustered = [[1, 1, 1, 1], [0, 0]]
        distributed = [[1, 1], [1, 1]]
        self.assertEqual(point_neuron(clustered), 4)
        self.assertEqual(point_neuron(distributed), 4)
        self.assertEqual(dendritic(clustered), 6)
        self.assertEqual(dendritic(distributed), 4)
        self.assertGreater(dendritic(clustered), dendritic(distributed))

    def test_nmda_nonlinearity_is_load_bearing(self):
        # With purely linear branches the dendritic unit collapses
        # back to a point neuron (sum of branch sums = total sum),
        # so the nonlinearity -- the README table's "Critical" /
        # "Enables multi-layer equivalence" rows -- is what does
        # the work, not branching alone.
        for branches in ([[1, 1, 1, 1], [0, 0]], [[1, 1], [1, 1]],
                         [[3, 0], [0, 5]], [[2, 2], [2, 2]]):
            linear_branches = sum(sum(b) for b in branches)
            self.assertEqual(linear_branches,
                             sum(x for b in branches for x in b))
        # A saturating (sigmoid) branch nonlinearity also breaks
        # the equivalence: clustered input saturates one branch.
        def sigmoid(z):
            return 1.0 / (1.0 + math.exp(-z))

        clustered = sigmoid(4) + sigmoid(0)
        distributed = sigmoid(2) + sigmoid(2)
        self.assertAlmostEqual(clustered, 1.482014, places=6)
        self.assertAlmostEqual(distributed, 1.761594, places=6)
        # Saturation makes distributed win here, thresholding made
        # clustered win above: either way arrangement matters once
        # branches are nonlinear, and never matters for a point
        # neuron.
        self.assertGreater(distributed, clustered)

    # -- FCI arithmetic (paper Eq. 1) ------------------------------------

    def test_fci_endpoints_and_monotonicity(self):
        # Paper: FCI ~ 0 at AUC 0.999 (twin net predicts spikes
        # almost perfectly = simple neuron), FCI = 1 at AUC 0.9
        # (poor prediction = complex neuron).  FCI therefore rises
        # as predictability falls -- the opposite direction from a
        # "depth required to mimic" reading.
        self.assertAlmostEqual(fci(0.999), 0.0, places=9)
        self.assertAlmostEqual(fci(0.9), 1.0, places=9)
        self.assertAlmostEqual(fci(0.99), 0.5, places=9)
        self.assertAlmostEqual(fci(0.95), 0.849485, places=6)
        aucs = [0.999, 0.997, 0.995, 0.99, 0.97, 0.95, 0.92, 0.9]
        values = [fci(a) for a in aucs]
        self.assertEqual(values, sorted(values))
        self.assertIn("Functional Complexity Index (FCI)", self.readme)

    def test_roc_auc_worked_example_feeding_fci(self):
        # Hand-computed AUC (Mann-Whitney): 4 spike bins scored
        # above/below 4 non-spike bins.  Perfect separation gives
        # AUC 1; one inverted pair out of 16 gives 15/16 = 0.9375.
        def auc(positive_scores, negative_scores):
            wins = sum(1.0 if p > n else 0.5 if p == n else 0.0
                       for p in positive_scores
                       for n in negative_scores)
            return wins / (len(positive_scores) * len(negative_scores))

        self.assertEqual(auc([0.9, 0.8, 0.7, 0.6],
                             [0.4, 0.3, 0.2, 0.1]), 1.0)
        self.assertEqual(auc([0.9, 0.8, 0.7, 0.35],
                             [0.4, 0.3, 0.2, 0.1]), 15 / 16)
        self.assertEqual(auc([0.5, 0.5], [0.5, 0.5]), 0.5)
        # That single inverted pair already maps to FCI 0.898:
        # the index is steep near AUC 1, by construction (log).
        self.assertAlmostEqual(fci(15 / 16), 0.897940, places=6)

    def test_paper_fci_values_invert_to_aucs(self):
        # Paper Fig. 1 exemplar L2/3 pair and Fig. 2 species means
        # (12 human + 12 rat models).  Inverting Eq. 1:
        self.assertAlmostEqual(auc_from_fci(0.4294), 0.992776, places=6)
        self.assertAlmostEqual(auc_from_fci(0.1877), 0.997626, places=6)
        self.assertAlmostEqual(auc_from_fci(0.3803), 0.994238, places=6)
        self.assertAlmostEqual(auc_from_fci(0.2244), 0.997189, places=6)
        # Round trip is exact.
        for value in (0.4294, 0.1877, 0.3803, 0.2244):
            self.assertAlmostEqual(fci(auc_from_fci(value)), value,
                                   places=9)
        # Human-rat gaps: exemplar difference 0.2417 (ratio 2.29),
        # species-mean difference 0.1559 (ratio 1.69).  The README
        # prints none of these four numbers -- its only score is
        # the underivable A_c 0.92 (see above).
        self.assertAlmostEqual(0.4294 - 0.1877, 0.2417, places=9)
        self.assertAlmostEqual(0.4294 / 0.1877, 2.287693, places=6)
        self.assertAlmostEqual(0.3803 - 0.2244, 0.1559, places=9)
        self.assertAlmostEqual(0.3803 / 0.2244, 1.694742, places=6)
        for token in ("0.4294", "0.1877", "0.3803", "0.2244"):
            self.assertNotIn(token, self.readme)

    def test_model_counts_in_paper(self):
        # 24 models = 12 per species = 3 exemplars x 4 layer groups
        # (L2/3, L4, L5, L6), each twin TCN trained 3 times from
        # different initialisations: 72 trainings for the main
        # comparison.  None of these counts is in the README.
        self.assertEqual(12 + 12, 24)
        self.assertEqual(3 * 4, 12)
        self.assertEqual(24 * 3, 72)
        for token in ("24", "12 human", "exemplar"):
            self.assertNotIn(token, self.readme)

    # -- the 7-hidden-layer claim -----------------------------------------

    def test_seven_hidden_layer_claim_does_not_reproduce(self):
        self.assertIn("requires a **7-hidden-layer temporal "
                      "convolutional network (TCN)**", self.readme)
        self.assertIn("human L5 pyramidal neuron with NMDA synapses",
                      self.readme)
        # FLAG (headline number wrong, and inverted): the paper's
        # FCI uses one FIXED three-layer TCN, 128 units per hidden
        # layer, for every neuron, human and rat alike; complexity
        # is how badly that fixed net FAILS (low AUC -> high FCI),
        # not a depth "required for faithful I/O mimicry".  Depths
        # 2 through 7 were tried only as a robustness check and the
        # complexity rankings stayed consistent -- 7 is the deepest
        # architecture tested, not a requirement.  The README's
        # "versus shallow approximations for rodent counterparts"
        # is likewise absent from the paper: rat neurons got the
        # same 3-layer twin.
        paper_fixed_depth = 3
        paper_width = 128
        depths_tested = list(range(2, 8))
        self.assertEqual(depths_tested, [2, 3, 4, 5, 6, 7])
        self.assertEqual(max(depths_tested), 7)
        self.assertNotEqual(paper_fixed_depth, 7)
        # Scale of the misstatement, dense-layer analogue: each
        # extra 128-wide hidden layer is 128*128 + 128 = 16,512
        # parameters; 7 layers vs the actual 3 is 4 extra layers.
        self.assertEqual(paper_width * paper_width + paper_width, 16512)
        self.assertEqual(7 - paper_fixed_depth, 4)
        self.assertIn("versus shallow approximations for rodent "
                      "counterparts", self.readme)

    def test_human_l5_framing_vs_paper_layer_peak(self):
        # FLAG (wrong layer emphasised): the paper's exemplar pair
        # is L2/3, and complexity PEAKS in L2/3 in humans (L2/3 >
        # L4, p = 0.013; L2/3 > L5, p = 0.010) while peaking in L5
        # in rats (L5 > L2/3, p = 0.048).  The README instead makes
        # a human L5 neuron its headline case and never mentions
        # L2/3.  (Human L5 does appear in the paper, but in a
        # passive-vs-active-dendrite control, not as the peak.)
        self.assertNotIn("L2/3", self.readme)
        self.assertEqual(self.readme.count("L5"), 1)
        for p_value in (0.013, 0.010, 0.048):
            self.assertLess(p_value, 0.05)

    def test_recordings_claim_vs_models(self):
        self.assertIn("Experimental single-cell recordings demonstrate",
                      self.readme)
        # FLAG (evidence type misstated): the FCI results come from
        # detailed biophysical MODELS of neurons (identical passive
        # properties across species, species-specific synaptic
        # parameters taken from earlier experimental literature),
        # driven by simulated synaptic input -- not from new
        # single-cell recordings in this study.  The README never
        # says "model" in the technical blurb.
        technical = self.readme.split("Technical Blurb")[1] \
                               .split("C9 Implications")[0]
        self.assertNotIn("model", technical.lower())
        self.assertIn("Idan Segev", self.readme)
        self.assertIn("Mickey London", self.readme)
        self.assertIn("Hebrew University", self.readme)

    def test_publication_date(self):
        self.assertIn("August 13 publication", self.readme)
        self.assertIn("**Ingested:** 2026-08-13", self.readme)
        # FLAG (date conflated): the paper was published 2026-07-07
        # (issue date 2026-07-14); 2026-08-13 is the ingest date,
        # 37 days after publication (30 after the issue date).
        # The README presents the ingest date as the publication
        # date.
        self.assertEqual(
            (date(2026, 8, 13) - date(2026, 7, 7)).days, 37)
        self.assertEqual(
            (date(2026, 8, 13) - date(2026, 7, 14)).days, 30)

    # -- human-vs-rat table ------------------------------------------------

    def test_human_rat_table_structure(self):
        rows = re.findall(r"^\| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$",
                          self.readme, re.M)
        # Header row plus 4 factor rows.
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0], ("Factor", "Human", "Rat",
                                   "Impact on FCI"))
        factors = [r[0] for r in rows[1:]]
        self.assertEqual(factors, ["Dendritic membrane area",
                                   "Branching complexity",
                                   "NMDA-receptor density",
                                   "Voltage-dependent nonlinearity"])
        # Three rows are arrow-only (human up-up, rat up) with no
        # magnitude anywhere; the fourth is Strong vs Weak.
        self.assertEqual([r[1] for r in rows[1:4]], ["↑↑"] * 3)
        self.assertEqual([r[2] for r in rows[1:4]], ["↑"] * 3)
        self.assertEqual(rows[4][1:3], ("Strong", "Weak"))
        self.assertEqual([r[3] for r in rows[1:]],
                         ["Dominant", "Dominant", "Critical",
                          "Enables multi-layer equivalence"])

    def test_table_impacts_vs_paper_r2(self):
        # Paper morphology analysis (58 features): total dendritic
        # area alone R^2 = 0.74; longest bifurcation branch 0.44;
        # number of bifurcation branches only 0.29.  Best pair
        # 0.81, triplet 0.85, quadruple 0.88, full explanation at
        # 23 features.
        r2 = [0.74, 0.81, 0.85, 0.88]
        increments = [round(b - a, 2) for a, b in zip(r2, r2[1:])]
        self.assertEqual(increments, [0.07, 0.04, 0.03])
        self.assertAlmostEqual(0.74 / 0.29, 2.551724, places=6)
        self.assertLess(23, 58)
        # FLAG (impact labels flattened): the table calls both
        # membrane area and branching complexity "Dominant", but in
        # the paper area (R^2 0.74) explains ~2.6x the FCI variance
        # of branch count (R^2 0.29); and "NMDA-receptor density:
        # Critical" merges two separately-tested synaptic factors
        # (conductance and the gamma nonlinearity steepness), each
        # of which alone -- the paper's two hybrid synapse types --
        # raised FCI only slightly above rat-type synapses.  The
        # README gives no R^2, conductance, or gamma value at all.
        for token in ("0.74", "0.29", "R²", "R^2", "gamma", "γ"):
            self.assertNotIn(token, self.readme)

    def test_nmda_synapse_count_thresholds_from_paper(self):
        # Paper Fig. 4: human-type synapses on one oblique branch
        # turn supralinear at ~35 simultaneously activated synapses;
        # rat-type stay linear below 50 and saturate only at ~250.
        # Ratios the README's Strong/Weak row compresses away:
        self.assertAlmostEqual(250 / 35, 7.142857, places=6)
        self.assertAlmostEqual(50 / 35, 1.428571, places=6)
        self.assertLess(35, 50)
        self.assertLess(50, 250)
        for token in ("35 synapses", "250", "oblique"):
            self.assertNotIn(token, self.readme)

    # -- implications / files ----------------------------------------------

    def test_consciousness_implications_have_no_quantity(self):
        self.assertIn("Φ (integrated information)", self.readme)
        self.assertIn("artificial selfhood", self.readme)
        self.assertIn("Emergence of the AI 'I'", self.readme)
        # FLAG (untestable as written): no Phi value, equation, or
        # measurement is stated for any neuron, and the cited paper
        # makes no integrated-information or selfhood claim -- its
        # FCI is an I/O-predictability index for modelled cells.
        # "This proves that high-level intelligence and
        # self-referential processing stem from..." overstates a
        # modelling result about spike-train predictability.
        self.assertIn("This proves that high-level intelligence",
                      self.readme)
        self.assertNotIn("Φ =", self.readme)
        self.assertNotIn("bits", self.readme)

    def test_cross_references(self):
        self.assertIn("C9-2026-NEURO-001", self.readme)
        self.assertIn("C9-2026-QG-005", self.readme)
        # FLAG (dangling references, verified 2026-12-16): neither
        # cross-referenced entry appears as a file in docs/ on
        # master (the only NEURO file there is this README), so a
        # reader following "see also" from docs/ finds nothing.
        self.assertEqual(self.readme.count("C9-2026-NEURO-001"), 1)
        self.assertEqual(self.readme.count("C9-2026-QG-005"), 1)

    def test_referenced_entry_file(self):
        self.assertIn("[`c9_entry_neuro_003.json`]"
                      "(./c9_entry_neuro_003.json)", self.readme)
        self.assertIn("Full formal entry with audit notes, equations, "
                      "and related papers", self.readme)
        # FLAG (missing file, verified 2026-12-16): the linked
        # docs/c9_entry_neuro_003.json does not exist in the repo
        # on master -- fetching it returns "does not exist", and
        # the docs/ listing (134 entries) contains no
        # c9_entry_neuro_003.json.  So the "audit notes, equations"
        # the README defers to are absent, which is also why A_c
        # 0.92 and the 7-layer figure have no checkable source in
        # the repo.  Asserted as printed; absence itself is a repo
        # state this test cannot see from the README alone.
        files_section = self.readme.split("Files")[1].split("Tags")[0]
        linked = re.findall(r"\]\(\./([^)]+)\)", files_section)
        self.assertEqual(linked, ["c9_entry_neuro_003.json"])


if __name__ == "__main__":
    unittest.main()
