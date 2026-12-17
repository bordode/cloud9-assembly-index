"""Worked experiment for docs/human-cortex-h01-signal.md (note 19).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: the conditional glia/neuron split implied by
"glia outnumber neurons 2:1" applied to about 57,000 cells
(about 38,000 glia / 19,000 neurons, *if* those two classes
partition the 57,000 -- the note does not say they do); synapses
per cell and, conditionally, per neuron (150 million / 57,000
and / 19,000), checked against the note's "thousands of weaker
connections to each neuron"; densities in the stated about
1 mm^3 (cells and synapses per mm^3 and per um^3, tissue volume
per cell and per synapse, with cube-root spacings as labelled
uniform-lattice toys); vessel length density (230 mm per mm^3,
length per cell, and a parallel-line toy spacing); dataset-size
ratios for 1.4 petabytes (bytes per synapse / cell / um^3 under
the decimal reading, with the binary reading quantified);
the weight of a maximal 50-synapse input against the conditional
per-neuron synapse total; a purely linear x1,000 scaling to
1 cm^3 as a labelled toy; internal consistency of the figures
repeated in Sources; and chronology (2024 paper, 5 Oct 2026
discovery reel, 2026-11-30 note).  Plus framing guards: lane,
sample and dataset caveats on the face of the note, the
interpretive Cloud-9 reading marked as such, attribution, and
the discovery-route-only credit.  Note resolves repo-layout
first (repo-layout/docs/<note>, or docs/<note> beside tests/ when
staged in a repo layout), then the sandbox sources/ fallback
(sources/docs/<note>).  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the H01 tissue itself.  Every input is an "about"
figure taken from the note; no exact counts, uncertainties,
sample dimensions, cell-type counts, or counting methods are
stated, so nothing here verifies Shapson-Coe et al. against the
paper.  The glia/neuron split, per-neuron synapse mean, lattice
spacings, voxel size, and cm^3 scaling are conditional or toy
arithmetic on those rounded inputs, labelled as such wherever
used; they assume uniform density / a two-class partition that
real cortex does not obey.  No assembly index is measured --
the note says so itself.

Flags found (asserted at their true state, not fudged):
  * FLAG 1 TWO-CLASS PARTITION NOT STATED: "57,000 cells" plus
    "glia outnumber neurons 2:1" yields 38,000/19,000 only if
    glia and neurons exhaust the 57,000.  The note never says
    that (vascular and other cells are not mentioned either
    way), so the split and every per-neuron figure derived from
    it are conditional, not stated.
  * FLAG 2 "MOST COMMON" AND THE NEW CLASS ARE UNCOUNTED:
    oligodendrocytes as most common cell type, the deep-layer
    orientation classification, and the previously unrecognized
    directionally oriented class carry no counts, shares,
    accuracies, or layer numbers in the note, so none can be
    checked from it.  (If "most common" meant more than all
    neurons as a class, oligodendrocytes would exceed half of
    the conditional 38,000 glia; the note does not say which
    comparison is meant.)
  * FLAG 3 "RARE" / "POWERFUL" / "THOUSANDS" UNQUANTIFIED:
    the 50-synapse figure is a maximum ("up to 50") with no
    frequency, distribution, mean, or physiological weight, and
    "thousands of weaker connections to each neuron" gives no
    connection count -- connections and synapses are different
    units (one axonal input can make many synapses), so the
    150-million synapse total cannot be turned into a
    connections-per-neuron figure from the note.
  * FLAG 4 ROUNDED INPUTS, NO EXACT VOLUME OR UNCERTAINTY:
    "about one cubic millimetre", "about 57,000", "about 230",
    "about 150 million", "1.4 petabytes" -- no exact sample
    dimensions/volume and no error ranges, so all densities
    here inherit an unstated rounding error.  "Petabytes" is
    also undefined: decimal (10^15 B) vs binary (2^50 B)
    readings differ by 12.6%, and with no bytes-per-voxel or
    voxel dimensions stated, no voxel size can be derived
    (the paper title's "petavoxel" is not a number in the note).
  * FLAG 5 NO WHOLE-CORTEX SCALING BASIS: the note gives no
    total cortical volume, so the inventory cannot be scaled
    to the whole cortex/brain from the note; the x1,000 cm^3
    figures below are a linear toy only, and one temporal-
    cortex sample from epilepsy surgery (caveat on the face)
    would not license uniform extrapolation anyway.
Clean: the figures repeated in Sources match the body exactly
(57,000 / 230 mm / 150 million / 1.4 PB / 2:1 / up to 50);
150M synapses over a conditional 19,000 neurons is ~7,895
synapses per neuron, the same order as "thousands ... to each
neuron"; chronology 2024 < 5 Oct 2026 < 2026-11-30 is coherent.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "human-cortex-h01-signal.md"


def _load():
    # Repo-layout first, then the sandbox sources/ fallback.
    for p in (_ROOT / "repo-layout" / "docs" / _NAME,
              _ROOT / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / "docs" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _num(s):
    return float(s.replace(",", ""))


class HumanCortexH01NoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"about ([\d,]+) cells, about ([\d,]+) "
                      r"millimetres of blood vessels, and about "
                      r"([\d,]+) million synapses in a dataset "
                      r"comprising ([\d.]+) petabytes", cls.text)
        assert m, "stated inventory figures not found"
        cls.cells = int(_num(m.group(1)))
        cls.vessel_mm = float(_num(m.group(2)))
        cls.synapses = int(_num(m.group(3))) * 1_000_000
        cls.petabytes = float(m.group(4))
        m = re.search(r"glia outnumber neurons (\d+):(\d+)", cls.text)
        assert m, "stated glia:neuron ratio not found"
        cls.ratio = (int(m.group(1)), int(m.group(2)))
        m = re.search(r"inputs of up to (\d+) synapses", cls.text)
        assert m, "stated max multisynaptic input not found"
        cls.max_input = int(m.group(1))

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections_lane_and_attribution(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources", "## Attribution"):
            self.assertIn(section, self.text, section)
        # Lane and limits on the face of the note.
        self.assertIn("Lane: L1 (established, peer-reviewed)",
                      self.text)
        self.assertIn("with the sample caveats stated below",
                      self.text)
        self.assertIn("read directly on 2026-11-30", self.text)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        # The reading disclaims exactly what it does not show.
        self.assertIn("does not measure a Cloud-9 assembly index",
                      self.text)
        self.assertIn("does not settle questions about "
                      "consciousness", self.text)
        # Attribution: paper for science, reel discovery-only.
        self.assertIn("Research note prepared by Ari for Dean "
                      "Bordode", self.text)
        self.assertIn("The reel is the discovery route only",
                      self.text)
        self.assertIn("credited as the discovery route only",
                      self.text)

    def test_sample_and_dataset_caveats_on_face(self):
        self.assertIn("Two cautions belong on the face of the note",
                      self.text)
        # Epilepsy-surgery provenance and its stated limits.
        self.assertIn("surgery to reach an epileptic focus",
                      self.text)
        self.assertIn("deemed normal by light-microscopy "
                      "neuropathological examination", self.text)
        self.assertIn("long-term epilepsy or its treatment could "
                      "not be excluded", self.text)
        # Dataset size is not memory capacity.
        self.assertIn("not a measure of the tissue's memory "
                      "capacity", self.text)
        self.assertIn("serial-section electron microscopy",
                      self.text)
        self.assertIn("human temporal cortex, the H01 sample",
                      self.text)

    def test_sources_and_chronology_coherent(self):
        self.assertIn("Shapson-Coe A. et al. (2024)", self.text)
        self.assertIn("*Science* 384(6696):eadk4858", self.text)
        self.assertIn("doi:10.1126/science.adk4858", self.text)
        self.assertIn("Gigi B (@gianluigiballarani), Instagram "
                      "reel, 5 October 2026", self.text)
        self.assertIn("Research note — 2026-11-30", self.text)
        # 2024 paper < 5 Oct 2026 reel < 30 Nov 2026 note,
        # 56 days from discovery reel to note.
        self.assertLess(date(2024, 12, 31), date(2026, 10, 5))
        self.assertEqual((date(2026, 11, 30)
                          - date(2026, 10, 5)).days, 56)

    def test_figures_repeated_in_sources_match_body(self):
        # Clean reproduction: every headline figure appears in
        # both the body and the Sources restatement, identically.
        self.assertEqual((self.cells, self.vessel_mm, self.synapses,
                          self.petabytes, self.ratio, self.max_input),
                         (57000, 230.0, 150_000_000, 1.4, (2, 1), 50))
        for token in ("57,000 cells", "150 million synapses",
                      "glia outnumber neurons 2:1"):
            self.assertEqual(self.text.count(token), 2, token)
        # "1.4 petabytes" occurs a third time in the dataset-size
        # caution, same value throughout.
        self.assertEqual(self.text.count("1.4 petabytes"), 3)
        # Vessel length: spelled out in body, abbreviated in
        # Sources, same value.
        self.assertIn("about 230 millimetres of blood vessels",
                      self.text)
        self.assertIn("about 230 mm of blood vessels", self.text)
        self.assertIn("rare axonal inputs up to 50 synapses",
                      self.text)

    # --- worked experiment: conditional cell split -----------------
    def test_conditional_glia_neuron_split_and_flag1(self):
        g, n = self.ratio
        # IF glia + neurons partition the 57,000 (FLAG 1: the note
        # does not state this), the 2:1 ratio gives exactly
        # 38,000 glia and 19,000 neurons, shares 2/3 and 1/3.
        neurons = self.cells * n / (g + n)
        glia = self.cells * g / (g + n)
        self.assertEqual((glia, neurons), (38000.0, 19000.0))
        self.assertEqual(glia + neurons, self.cells)
        self.assertAlmostEqual(glia / self.cells, 2 / 3, places=12)
        self.assertAlmostEqual(neurons / self.cells, 1 / 3, places=12)
        # FLAG 1 at true state: no statement that the two classes
        # exhaust the cell count, and no other class counted.
        for absent in ("remaining cells", "other cells",
                       "endothelial", "pericyte", "microglia"):
            self.assertNotIn(absent, self.text, absent)

    def test_flag2_most_common_and_new_class_uncounted(self):
        self.assertIn("oligodendrocytes were the most common cell "
                      "type", self.text)
        self.assertIn("previously unrecognized class of "
                      "directionally oriented neurons in deep "
                      "layers", self.text)
        self.assertIn("classified by dendritic orientation",
                      self.text)
        # FLAG 2: no count/share for any cell type, no layer
        # numbers, no classification accuracy -- the only
        # percentages in the note would be "%", and there are none.
        self.assertNotIn("%", self.text)
        for absent in ("layer 5", "layer 6", "accuracy",
                       "oligodendrocytes (", "excitatory neurons ("):
            self.assertNotIn(absent, self.text, absent)
        # Conditional bound only: IF "most common" meant more
        # than all neurons as a class (>19,000), oligodendrocytes
        # would be >50% of the conditional 38,000 glia.  The note
        # does not say which comparison is meant, so this is a
        # bound on a reading, not a finding.
        self.assertEqual(19000 / 38000, 0.5)

    # --- worked experiment: synapses per cell / neuron -------------
    def test_synapses_per_cell_and_conditional_per_neuron(self):
        # Unconditional on the stated totals: ~2,632 synapses per
        # cell of any type.
        self.assertAlmostEqual(self.synapses / self.cells,
                               2631.58, places=2)
        # Conditional on FLAG 1's partition (19,000 neurons) and
        # on all synapses landing on neurons: ~7,895 synapses per
        # neuron -- the same order as the note's "thousands of
        # weaker connections to each neuron" (clean at order-of-
        # magnitude level; units differ, see FLAG 3).
        per_neuron = self.synapses / 19000
        self.assertAlmostEqual(per_neuron, 7894.74, places=2)
        self.assertTrue(1000 <= per_neuron < 10000)
        self.assertIn("thousands of weaker connections to each "
                      "neuron", self.text)
        # Sensitivity to the partition assumption: if neurons were
        # e.g. 10% fewer/more than 19,000 (toy perturbation, not
        # note data), the mean moves to ~8,772 / ~7,177 -- still
        # "thousands", so that qualitative claim is robust to
        # plausible partition error even though the exact mean
        # is not stated anywhere.
        self.assertAlmostEqual(self.synapses / (19000 * 0.9),
                               8771.93, places=2)
        self.assertAlmostEqual(self.synapses / (19000 * 1.1),
                               7177.03, places=2)

    def test_max_input_weight_and_flag3_unquantified_rarity(self):
        self.assertEqual(self.max_input, 50)
        self.assertIn("rare powerful axonal inputs", self.text)
        # A maximal 50-synapse input is 0.633% of the conditional
        # ~7,895-synapse per-neuron total; against a bare
        # "thousands" denominator it is 5.0% of 1,000 and 0.56%
        # of 9,000 -- i.e. one such input is a small share of a
        # neuron's synapses but 50x a single-synapse connection.
        self.assertAlmostEqual(50 / (self.synapses / 19000) * 100,
                               0.6333, places=4)
        self.assertAlmostEqual(50 / 1000, 0.05, places=12)
        self.assertAlmostEqual(50 / 9000, 0.00556, places=5)
        # FLAG 3 at true state: "rare" and "powerful" carry no
        # frequency, distribution, or physiological measure, and
        # no connection (as opposed to synapse) count is stated.
        for absent in ("median", "mean of", "distribution",
                       "connections in total", "millivolt", "EPSP"):
            self.assertNotIn(absent, self.text, absent)

    # --- worked experiment: densities in about 1 mm^3 --------------
    def test_densities_and_lattice_toys(self):
        self.assertIn("about one cubic millimetre", self.text)
        # Taking the volume as exactly 1 mm^3 = 10^9 um^3 (FLAG 4:
        # "about", no exact dimensions stated):
        # 57,000 cells/mm^3; 0.15 synapses/um^3.
        self.assertEqual(self.cells / 1.0, 57000)
        self.assertAlmostEqual(self.synapses / 1e9, 0.15, places=12)
        # Tissue volume per cell ~17,544 um^3, per synapse
        # ~6.67 um^3.
        self.assertAlmostEqual(1e9 / self.cells, 17543.86, places=2)
        self.assertAlmostEqual(1e9 / self.synapses, 6.6667, places=4)
        # Uniform cubic-lattice TOY spacings (reference values,
        # not anatomy -- real cells/synapses are not on a lattice
        # and most volume is neuropil/processes): ~26.0 um between
        # cell centres, ~1.88 um between synapses.
        self.assertAlmostEqual((1e9 / self.cells) ** (1 / 3),
                               25.98, places=2)
        self.assertAlmostEqual((1e9 / self.synapses) ** (1 / 3),
                               1.88, places=2)

    def test_vessel_length_density_and_spacing_toy(self):
        # 230 mm of vessel per ~1 mm^3: length density
        # 230 mm/mm^3; ~4.04 um of vessel length per cell;
        # ~652,174 synapses and ~248 cells per mm of vessel.
        self.assertAlmostEqual(self.vessel_mm * 1000 / self.cells,
                               4.035, places=3)
        self.assertAlmostEqual(self.synapses / self.vessel_mm,
                               652173.91, places=2)
        self.assertAlmostEqual(self.cells / self.vessel_mm,
                               247.83, places=2)
        # Parallel-line TOY: length density 230 /mm^2 implies a
        # mean line spacing of sqrt(1/230) mm = ~65.9 um if the
        # vessels were a regular parallel array (they are not;
        # no vessel diameter or volume fraction is stated, so no
        # vascular volume can be derived -- FLAG, asserted below).
        self.assertAlmostEqual(math.sqrt(1 / 230) * 1000,
                               65.94, places=2)
        for absent in ("diameter", "volume fraction", "capillar"):
            self.assertNotIn(absent, self.text, absent)

    # --- worked experiment: dataset size ---------------------------
    def test_dataset_size_ratios_and_flag4_unit_ambiguity(self):
        # Decimal reading: 1.4 PB = 1.4 x 10^15 bytes.
        nbytes = self.petabytes * 1e15
        # ~9.33 MB of dataset per synapse, ~24.56 GB per cell,
        # 1.4 MB per um^3 of tissue.
        self.assertAlmostEqual(nbytes / self.synapses / 1e6,
                               9.3333, places=4)
        self.assertAlmostEqual(nbytes / self.cells / 1e9,
                               24.5614, places=4)
        self.assertAlmostEqual(nbytes / 1e9 / 1e6, 1.4, places=12)
        # FLAG 4: binary reading 1.4 PiB = 1.4 x 2^50 bytes is
        # 12.59% larger; the note does not define the unit, so
        # every per-unit figure above carries that ambiguity on
        # top of the "about" rounding.
        self.assertAlmostEqual(2 ** 50 / 1e15, 1.1259, places=4)
        self.assertNotIn("bytes per voxel", self.text)
        self.assertNotIn("voxel size", self.text)
        # Conditional TOY only: IF 1 byte/voxel (not stated), then
        # 1.4 x 10^15 voxels in 10^18 nm^3 gives ~714 nm^3/voxel,
        # a ~8.94 nm cube.  Reference value for the toy; the note
        # itself licenses no voxel-size claim ("petavoxel" occurs
        # only inside the cited paper title).
        self.assertAlmostEqual(1e18 / nbytes, 714.29, places=2)
        self.assertAlmostEqual((1e18 / nbytes) ** (1 / 3),
                               8.94, places=2)
        self.assertEqual(self.text.count("petavoxel"), 1)
        self.assertIn("A petavoxel fragment of human cerebral "
                      "cortex", self.text)

    def test_flag4_rounded_inputs_no_uncertainty_stated(self):
        # Every headline input is hedged or rounded, and no exact
        # volume, dimensions, or error range appears anywhere.
        # Seven hedged figures: about one / 57,000 / 230 /
        # 150 million in the body, the last three repeated in
        # Sources (1.4 petabytes itself is unhedged but rounded).
        self.assertEqual(len(re.findall(
            r"about (?:one|57,000|230|150 million)", self.text)), 7)
        for absent in ("±", " x ", "dimensions", "exact volume",
                       "confidence", "standard error"):
            self.assertNotIn(absent, self.text, absent)

    # --- toy scaling + flag 5 ---------------------------------------
    def test_linear_cm3_scaling_toy_and_flag5(self):
        # Purely linear x1,000 TOY (1 cm^3 = 1,000 mm^3 at H01
        # densities, uniform-density assumption stated, not
        # biology): 57 million cells, 150 billion synapses,
        # 230 m of vessels, 1,400 PB = 1.4 EB of dataset.
        self.assertEqual(self.cells * 1000, 57_000_000)
        self.assertEqual(self.synapses * 1000, 150_000_000_000)
        self.assertEqual(self.vessel_mm * 1000 / 1000, 230.0)
        self.assertEqual(self.petabytes * 1000, 1400.0)
        # FLAG 5 at true state: no whole-cortex/brain volume is
        # given, so no whole-organ total can be computed from
        # the note, and the sample caveats above bar treating
        # the toy as an extrapolation.
        for absent in ("whole cortex", "whole brain",
                       "entire cortex", "cm³", "cubic centimetre"):
            self.assertNotIn(absent, self.text, absent)


if __name__ == "__main__":
    unittest.main()
