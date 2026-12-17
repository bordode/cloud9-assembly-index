"""Worked experiment for docs/fly-connectome-assembly-signal.md (note 17).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: mean chemical synapses per neuron and mean neurons
per annotated cell type, as the one-sided bounds the note's
inequalities actually support; how far the reel's "over 160,000
neurons" sits from the brain-only 139,255; graph arithmetic on
the stated counts (possible directed/undirected neuron pairs and
the synapse count as a share of them); chronology (Nature package
2 Oct 2024, NIH report 22 Oct 2024, discovery reel 12 Nov 2026,
note 2026-11-29) and the cited page span; and two clearly
labelled toys -- a naive description-length encoding of the
parts-and-joins inventory (neuron IDs, type labels, synapse list)
and linear-vs-quadratic scaling if the brain doubled at constant
mean degree versus constant pair density.  Plus framing guards:
lane/limits on the face of the note, the brain-only vs BANC
distinction, and attribution.  Note resolves repo-layout first
(docs/<note> beside tests/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the connectome itself: no assembly index is
measured (the note says so), and no copy number per cell type,
motif count, region count, projectome size, proofreading error
rate, or completeness fraction is stated, so the Cloud-9 reading
("organization, not any neuron alone") stays qualitative here.
The synapse and cell-type counts are lower bounds ("more than"),
so every ratio below is a bound, not a value.  Treating synapses
as graph edges overstates distinct-pair coverage, because many
synapses can join the same pair; the density figures are an
arithmetic ceiling on pair coverage, not connectivity.  The
encoding and scaling toys use invented schemes/assumptions,
labelled as such, with reference values stated; they show the
shape of the inventory claim, not a measured assembly cost.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 INEQUALITIES GIVE BOUNDS ONLY, AND ONE RATIO IS
    INDETERMINATE: synapses (>50M) and cell types (>8,400) are
    both lower bounds, so synapses-per-neuron is only >359.05
    and neurons-per-type only <16.58 (the latter also assuming
    every neuron is typed, which the note does not state);
    synapses-per-cell-type (>50M / >8,400) cannot be bounded in
    either direction from the note at all.
  * FLAG 2 BANC FIGURE UNVERIFIED ON THE NOTE'S OWN TERMS: the
    reel's "over 160,000 neurons" is attributed to the later
    brain-and-nerve-cord (BANC) dataset via secondary coverage,
    with no BANC paper, exact count, or date cited; the note
    itself marks it "needing a direct check ... before use".
    All that reproduces is the gap: at least 20,745 neurons,
    at least 14.90% above the brain-only count.
  * FLAG 3 NINE-PAPER PACKAGE, TWO PAPERS CITED: the finding
    rests on a "nine-paper package" but Sources lists only
    Dorkenwald et al. and Schlegel et al.; the other seven are
    unnamed, so the package size cannot be checked from the
    note's own bibliography.
  * FLAG 4 COMPLETENESS AND READING UNQUANTIFIED: "complete
    wiring diagram" carries no completeness/error figure, and
    copy numbers, motifs, regions, and any comparator species
    are absent, so neither completeness nor any scaling claim
    across brains can be recomputed from the note.
Clean: 139,255 is stated consistently three times; the reel
figure demonstrably does not match it (>=14.90% higher);
2 Oct 2024 < 22 Oct 2024 (20 days) < 12 Nov 2026 < 2026-11-29
(17 days after the reel, 788 days after the package); Nature
634:124-138 is a 15-page span; lane, verify-before-citing, and
"does not measure a Cloud-9 assembly index" are on the face.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "fly-connectome-assembly-signal.md"


def _load():
    # Repo-layout first (docs/ beside tests/), then sandbox
    # sources/ fallback (sources/docs/ or sources/ flat).
    for p in (_ROOT / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / "docs" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _num(s):
    return float(s.replace(",", ""))


class FlyConnectomeNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"adult fruit fly brain: ([\d,]+) neurons and "
                      r"more than ([\d,]+) million chemical synapses",
                      cls.text)
        assert m, "stated neuron/synapse counts not found"
        cls.neurons = int(_num(m.group(1)))
        cls.syn_lb = int(_num(m.group(2))) * 1_000_000
        m = re.search(r"more than ([\d,]+) cell types", cls.text)
        assert m, "stated cell-type count not found"
        cls.types_lb = int(_num(m.group(1)))
        m = re.search(r"over ([\d,]+) neurons", cls.text)
        assert m, "reel neuron figure not found"
        cls.reel_lb = int(_num(m.group(1)))

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections_and_lane(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources", "## Attribution"):
            self.assertIn(section, self.text, section)
        # Lane/limits on the face: L1, NIH-reported summary,
        # verify first, interpretive reading marked as such.
        self.assertIn("Lane: L1 (established, peer-reviewed)",
                      self.text)
        self.assertIn("as reported by NIH", self.text)
        self.assertIn("verify against the papers before citing",
                      self.text)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        self.assertIn("The connectome does not measure a Cloud-9 "
                      "assembly index", self.text)
        self.assertIn("measurement before moralizing", self.text)

    def test_attribution_and_discovery_route(self):
        self.assertIn("Research note prepared by Ari for Dean "
                      "Bordode", self.text)
        self.assertIn("attributed to the FlyWire Consortium papers",
                      self.text)
        self.assertIn("Amy Robinson Sterling is credited for the "
                      "Connectome Atlas visualization resource",
                      self.text)
        self.assertIn("Logan Bright's reel is credited as the "
                      "discovery route only", self.text)
        self.assertIn("scientific claims above rest on the FlyWire "
                      "papers, not the reel", self.text)
        self.assertIn("10.1038/s41586-024-07558-y", self.text)
        self.assertIn("Dorkenwald", self.text)
        self.assertIn("Schlegel", self.text)

    def test_chronology_and_page_span(self):
        self.assertIn("Research note — 2026-11-29", self.text)
        self.assertIn("2 October 2024", self.text)
        self.assertIn("(22 October 2024)", self.text)
        self.assertIn("12 November 2026", self.text)
        package = date(2024, 10, 2)
        nih = date(2024, 10, 22)
        reel = date(2026, 11, 12)
        note = date(2026, 11, 29)
        self.assertLess(package, nih)
        self.assertLess(nih, reel)
        self.assertLess(reel, note)
        self.assertEqual((nih - package).days, 20)
        self.assertEqual((note - reel).days, 17)
        self.assertEqual((note - package).days, 788)
        # Nature 634:124-138 inclusive is 15 pages.
        self.assertIn("Nature* 634:124–138", self.text)
        self.assertEqual(138 - 124 + 1, 15)

    # --- worked experiment: stated counts and bounds --------------
    def test_counts_consistent_and_bounds(self):
        self.assertEqual(self.neurons, 139255)
        self.assertEqual(self.syn_lb, 50_000_000)
        self.assertEqual(self.types_lb, 8400)
        # 139,255 stated three times (finding, numbers note,
        # sources) -- internally consistent.
        self.assertEqual(self.text.count("139,255"), 3)
        # FLAG 1: ">50M synapses" gives only a lower bound on the
        # mean: >359.05 synapses per neuron (outgoing), hence
        # >718.11 mean total degree counting in + out.
        self.assertAlmostEqual(self.syn_lb / self.neurons, 359.0535,
                               places=4)
        self.assertAlmostEqual(2 * self.syn_lb / self.neurons,
                               718.1071, places=4)
        # ">8,400 types" gives only an upper bound on mean copy
        # number: <16.578 neurons per type, and that only if
        # every neuron is typed -- not stated in the note.
        self.assertAlmostEqual(self.neurons / self.types_lb,
                               16.5780, places=4)
        self.assertNotIn("every neuron", self.text.replace(
            "Every neuron is a part", ""))
        # Synapses per cell type is indeterminate: numerator and
        # denominator are both lower bounds, so 50M/8,400 =
        # 5,952.38 is neither a floor nor a ceiling.  Witness:
        # (60M, 12,000 types) gives 5,000 < 5,952.38 while
        # (90M, 9,000 types) gives 10,000 > 5,952.38, and both
        # satisfy the note's inequalities.
        naive = self.syn_lb / self.types_lb
        self.assertAlmostEqual(naive, 5952.3810, places=4)
        self.assertLess(60_000_000 / 12_000, naive)
        self.assertGreater(90_000_000 / 9_000, naive)

    def test_flag2_reel_figure_gap_and_banc_unverified(self):
        self.assertEqual(self.reel_lb, 160000)
        # The mismatch the note asserts reproduces: "over 160,000"
        # is at least 20,745 neurons and at least 14.90% above
        # the brain-only 139,255 (ratio at least 1.1490x).
        self.assertEqual(self.reel_lb - self.neurons, 20745)
        self.assertAlmostEqual(self.reel_lb / self.neurons, 1.1490,
                               places=4)
        self.assertAlmostEqual(
            (self.reel_lb - self.neurons) / self.neurons * 100,
            14.8971, places=4)
        self.assertIn("That figure does not match the 2024 "
                      "brain-only connectome", self.text)
        self.assertIn("The two datasets should not be conflated",
                      self.text)
        # FLAG 2: BANC attribution is secondary and unchecked on
        # the note's own terms; no BANC citation or exact count.
        self.assertIn("brain-and-nerve-cord (BANC)", self.text)
        self.assertIn("as reported in secondary coverage", self.text)
        self.assertIn("needing a direct check against the BANC "
                      "paper before use", self.text)
        self.assertIn("need a direct check before use", self.text)
        # No exact BANC neuron count anywhere: 160,000 is the
        # only six-figure count besides 139,255.
        six = set(re.findall(r"\b\d{3},\d{3}\b", self.text))
        self.assertEqual(six, {"139,255", "160,000"})

    def test_flag3_nine_paper_package_two_cited(self):
        self.assertIn("nine-paper package", self.text)
        # FLAG 3: Sources lists exactly two Nature papers; the
        # other seven of the nine are unnamed in the note.
        sources = self.text.split("## Sources", 1)[1].split(
            "## Attribution", 1)[0]
        bullets = [ln for ln in sources.splitlines()
                   if ln.startswith("- ")]
        self.assertEqual(len(bullets), 3)  # 2 papers + discovery
        self.assertEqual(sources.count("*Nature*"), 2)
        self.assertEqual(9 - 2, 7)

    def test_flag4_completeness_and_reading_unquantified(self):
        self.assertIn("complete wiring diagram", self.text)
        self.assertIn("complete, checkable parts-and-joins "
                      "inventory", self.text)
        # FLAG 4: no completeness fraction, error rate, copy
        # numbers, motif/region counts, or comparator species --
        # no percentage appears anywhere in the note.
        self.assertNotIn("%", self.text)
        for absent in ("error rate", "accuracy", "motifs are",
                       "human brain", "mouse"):
            self.assertNotIn(absent, self.text, absent)
        # The reading's key quantities are named, not numbered.
        self.assertIn("a copy number across the brain", self.text)
        self.assertIn("through what motifs", self.text)
        self.assertIn("projectome", self.text)
        # Regions are named ("between brain regions") but never
        # counted -- no number attaches to them.
        self.assertIn("between brain regions", self.text)
        self.assertIsNone(re.search(r"\d[\d,]* (?:brain )?regions",
                                    self.text))

    # --- worked experiment: graph arithmetic ----------------------
    def test_pair_counts_and_density_ceiling(self):
        n = self.neurons
        directed = n * (n - 1)
        undirected = directed // 2
        self.assertEqual(directed, 19_391_815_770)
        self.assertEqual(undirected, 9_695_907_885)
        # >50M synapses against ~19.39B possible directed pairs:
        # the synapse count is >0.2578% of directed pairs
        # (>0.5157% of undirected).  Because many synapses share
        # a pair, distinct-pair coverage is at most the synapse
        # count, so these are ceilings on coverage share at the
        # stated lower bound, not measured connectivity -- the
        # note states no distinct-connection count.
        self.assertAlmostEqual(self.syn_lb / directed * 100,
                               0.2578, places=4)
        self.assertAlmostEqual(self.syn_lb / undirected * 100,
                               0.5157, places=4)
        self.assertNotIn("connections", self.text)
        # Sparsity shape: mean out-degree bound (359.05) is
        # ~0.26% of the 139,254 possible targets per neuron.
        self.assertAlmostEqual(
            (self.syn_lb / n) / (n - 1) * 100, 0.2578, places=4)

    # --- toy 1: naive description length of the inventory ---------
    def test_toy_naive_encoding_of_parts_and_joins(self):
        # Illustrative only (invented scheme, reference values
        # stated): fixed-width IDs need ceil(log2(139,255)) = 18
        # bits per neuron (log2 = 17.087); a type label needs
        # ceil(log2(8,400)) = 14 bits at the stated bound
        # (log2 = 13.036, so >=14 bits, more if types exceed
        # 16,384).  A synapse as two IDs is 36 bits, so >50M
        # synapses encode to >225.0 MB naive, while the type
        # catalogue assignment for all neurons is ~0.244 MB --
        # the joins list dwarfs the parts list by ~923x in this
        # toy, the arithmetic shape of "organization, not any
        # neuron alone".  No compression, weights, geometry, or
        # synapse strengths -- not an assembly index.
        id_bits = math.ceil(math.log2(self.neurons))
        type_bits = math.ceil(math.log2(self.types_lb))
        self.assertEqual((id_bits, type_bits), (18, 14))
        self.assertAlmostEqual(math.log2(self.neurons), 17.0874,
                               places=4)
        self.assertAlmostEqual(math.log2(self.types_lb), 13.0362,
                               places=4)
        syn_bytes_lb = self.syn_lb * 2 * id_bits / 8
        type_bytes = self.neurons * type_bits / 8
        self.assertEqual(syn_bytes_lb, 225_000_000)
        self.assertAlmostEqual(type_bytes, 243_696.25, places=2)
        self.assertAlmostEqual(syn_bytes_lb / type_bytes, 923.3,
                               delta=0.5)
        # Even at the information-theoretic floor (17.087 bits
        # per ID, no rounding) the synapse list exceeds 213 MB.
        floor_mb = self.syn_lb * 2 * math.log2(self.neurons) / 8 / 1e6
        self.assertAlmostEqual(floor_mb, 213.59, delta=0.05)
        self.assertIn("parts list", self.text)
        self.assertIn("joining step", self.text)

    # --- toy 2: scaling shape, constant degree vs density ---------
    def test_toy_scaling_linear_vs_quadratic(self):
        # Illustrative only: the note gives no comparator brain
        # and no scaling law (FLAG 4).  If a brain twice this
        # size kept the same mean synapses per neuron, synapses
        # would double (>100M); if it kept the same share of
        # possible pairs, they would roughly quadruple (>200M,
        # exactly x(2N(2N-1))/(N(N-1)) = 4.000014x).  Which, if
        # either, holds across brains cannot be read from this
        # single-system inventory.
        n = self.neurons
        self.assertEqual(2 * self.syn_lb, 100_000_000)
        quad_factor = (2 * n * (2 * n - 1)) / (n * (n - 1))
        self.assertAlmostEqual(quad_factor, 4.000014, places=6)
        self.assertAlmostEqual(quad_factor * self.syn_lb / 1e6,
                               200.0007, places=4)
        # Tenfold neurons: linear x10 (>500M) vs density-held
        # x~100.00065 (>5.0B) -- two orders of magnitude apart,
        # so any cross-brain assembly comparison needs the
        # degree/density question settled first.
        ten_factor = (10 * n * (10 * n - 1)) / (n * (n - 1))
        self.assertAlmostEqual(ten_factor, 100.000646, places=6)
        self.assertGreater(ten_factor / 10, 9.99)


if __name__ == "__main__":
    unittest.main()
