"""Worked experiment + guards for docs/evo-bacteriophage-genome-design-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): Evo 1 and Evo 2 generated whole phage genomes on a
PhiX174 template (~5.4 kb, 11 genes) for E. coli C; nearly 300
designs were synthesized and tested, yielding 16 viable phages;
one viable phage carries an evolutionarily distant DNA-packaging
protein confirmed by cryo-EM; a designed-phage mixture overcame
PhiX174-resistant E. coli where a natural mixture could not.
Recomputes: the nominal 16/300 yield, failure count, and designs
per viable phage; the yield range under plausible readings of
"nearly 300"; a Wilson interval for the yield (labelled toy --
the note states no interval); template scale (bp per gene and
genes per kb as a partition toy); the nominal 4^5400 sequence
space (labelled toy -- the model does not sample uniformly, and
the note makes no such claim); the distant-packaging phage as a
share of viable phages and of designs; and the bioRxiv
2025-09-12 -> note 2026-12-03 chronology.  Files resolve
repo-layout first (parents[1]/docs/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether any phage is viable, specific, fit, or able to overcome
resistance.  No genome sequence, assay, titre, kinetics curve,
host-range panel, or source paper is fetched here; the note
gives no exact denominator, no per-model (Evo 1 vs Evo 2)
breakdown, no sequence-identity or mutation count versus
PhiX174, no cocktail size, and no fitness or kinetics values, so
none of those can be recomputed -- the tests assert those
absences plainly instead of filling them in.  The yield and
sequence-space calculations are arithmetic on the stated inputs,
not evidence for the design claim, and no assembly index is
computed (the note says the same).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 IMPRECISE DENOMINATOR: "nearly 300" synthesized
    designs and 16 viable give no exact yield.  At exactly 300
    the yield is 5.33% (284 failures, 18.75 designs per viable
    phage); at 280-299 it is 5.35-5.71%.  The note's "low
    yield" holds under every such reading, but no percentage in
    the note can be checked because none is stated.
  * FLAG 2 UNQUANTIFIED LOAD-BEARING CLAIMS: "strong host
    specificity", "diverse fitness profiles", "competitive
    infection kinetics", and "rapidly overcame" resistance
    carry no values, times, titres, host panel, or cocktail
    size; the designed-vs-natural mixture comparison is binary
    (overcame / could not) with no rate or replicate count.
    None can be checked from the note.
  * FLAG 3 L1 / READ-FIRSTHAND SCOPE IS NARROWER THAN IT
    SOUNDS: the note's L1 lane rests on the structured abstract
    and introduction read directly, not the full paper's
    methods/results; the "first generative design" priority
    claim is the authors' framing, with no prior-art check
    stated in the note.
Clean: low-yield direction under any "nearly 300" reading,
~5.4 kb / 11-gene template scale, one distant-packaging phage
as 1/16 of viable designs, bioRxiv -> note chronology, and the
framing (interpretive Cloud-9 reading, viability explicitly not
an assembly-index measurement, scope limits, reel as discovery
route only).
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "evo-bacteriophage-genome-design-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

VIABLE = 16
DESIGNS_NOMINAL = 300          # "nearly 300" -- see FLAG 1
TEMPLATE_KB = 5.4
TEMPLATE_GENES = 11
DISTANT_PACKAGING = 1


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["sixteen viable phages", "Evo 1 and Evo 2",
                  "ΦX174", "*Escherichia coli* C", "Nearly 300",
                  "16 viable phages", "~5.4 kb, 11 genes",
                  "Cryo-electron microscopy",
                  "10.1126/science.aec2657",
                  "bioRxiv 2025.09.12.675911"]:
            self.assertIn(s, t)

    def test_nominal_yield_at_exactly_300(self):
        # FLAG 1: at the nominal denominator the yield is
        # 16/300 = 5.33%, with 284 failures (94.67%) and 18.75
        # synthesized designs per viable phage.
        self.assertAlmostEqual(VIABLE / DESIGNS_NOMINAL * 100,
                               5.3333, places=4)
        self.assertEqual(DESIGNS_NOMINAL - VIABLE, 284)
        self.assertAlmostEqual(
            (DESIGNS_NOMINAL - VIABLE) / DESIGNS_NOMINAL * 100,
            94.6667, places=4)
        self.assertEqual(DESIGNS_NOMINAL / VIABLE, 18.75)
        self.assertIn("low yield", note_text())

    def test_nearly_300_sensitivity_range(self):
        # FLAG 1: "nearly 300" is not an exact denominator.
        # Across 280-299 the yield stays 5.35-5.71% -- "low"
        # either way, but no single percentage is the note's.
        yields = [VIABLE / n * 100 for n in range(280, 300)]
        self.assertAlmostEqual(min(yields), 5.3512, places=4)
        self.assertAlmostEqual(max(yields), 5.7143, places=4)
        self.assertTrue(all(y < 6.0 for y in yields))
        # Even stretching "nearly" down to 250 gives only 6.4%.
        self.assertAlmostEqual(VIABLE / 250 * 100, 6.4, places=10)
        t = note_text()
        self.assertIn("nearly 300 synthesized designs", t)
        self.assertNotIn("%", t)   # no yield percentage stated

    def test_yield_uncertainty_wilson_toy(self):
        # Worked toy: the note states no interval.  A 95% Wilson
        # interval for 16/300 is roughly 3.3-8.5% -- the count
        # is small enough that the yield is only loosely pinned
        # even before the "nearly" denominator vagueness.
        p, n, z = VIABLE / DESIGNS_NOMINAL, DESIGNS_NOMINAL, 1.959964
        den = 1 + z * z / n
        centre = (p + z * z / (2 * n)) / den
        half = z * math.sqrt(p * (1 - p) / n
                             + z * z / (4 * n * n)) / den
        self.assertAlmostEqual((centre - half) * 100, 3.309,
                               places=3)
        self.assertAlmostEqual((centre + half) * 100, 8.487,
                               places=3)
        self.assertNotIn("confidence interval", note_text())

    def test_template_scale_partition_toy(self):
        # ~5.4 kb / 11 genes = ~491 bp per gene and ~2.04 genes
        # per kb IF the genome partitioned evenly -- a labelled
        # toy only: the note states no gene lengths, overlaps,
        # or regulatory-element sizes, so no coding density or
        # per-gene budget follows from it.
        self.assertAlmostEqual(TEMPLATE_KB * 1000 / TEMPLATE_GENES,
                               490.91, places=2)
        self.assertAlmostEqual(TEMPLATE_GENES / TEMPLATE_KB,
                               2.037, places=3)
        t = note_text()
        for s in ["overlap", "coding density", "gene length"]:
            self.assertNotIn(s, t)

    def test_sequence_space_toy(self):
        # Worked toy, NOT a note claim: a 5,400-base genome has
        # 4^5400 possible sequences (log10 ~3,251; 10,800 bits
        # at 2 bits/base).  The model proposes from learned
        # constraints, not uniform sampling, so this bounds the
        # space, not the difficulty -- and the note never
        # frames it this way.
        self.assertAlmostEqual(5400 * math.log10(4), 3251.12,
                               places=2)
        self.assertEqual(2 * 5400, 10800)
        t = note_text()
        for s in ["4^", "sequence space", "bits"]:
            self.assertNotIn(s, t)

    def test_distant_packaging_shares(self):
        # One confirmed case is 1/16 = 6.25% of viable phages
        # and ~0.33% of nominal designs.  The note gives no
        # cryo-EM sample size, so no prevalence among the other
        # 15 (examined or not) can be inferred.
        self.assertEqual(DISTANT_PACKAGING / VIABLE * 100, 6.25)
        self.assertAlmostEqual(
            DISTANT_PACKAGING / DESIGNS_NOMINAL * 100, 0.3333,
            places=4)
        t = note_text()
        self.assertIn("one generated phage uses an "
                      "evolutionarily distant DNA-packaging "
                      "protein", t)
        self.assertNotRegex(t, r"cryo-EM[^.]*\d+\s+of")

    def test_no_per_model_breakdown(self):
        # Two models are named but the 16 viable phages are not
        # split between Evo 1 and Evo 2, so no per-model yield
        # or comparison follows from the note.
        t = note_text()
        self.assertIn("Evo 1 and Evo 2", t)
        self.assertNotRegex(t, r"Evo 1[^.]*\d+\s+viable")
        self.assertNotRegex(t, r"Evo 2[^.]*\d+\s+viable")
        self.assertNotIn("per model", t)

    def test_chronology_preprint_to_note(self):
        # bioRxiv 2025.09.12 -> note dated / paper read
        # 2026-12-03: 447 days.  The Science read and the note
        # share a date; the reel was shared the same day too.
        gap = (datetime.date(2026, 12, 3)
               - datetime.date(2025, 9, 12)).days
        self.assertEqual(gap, 447)
        t = note_text()
        self.assertIn("Research note — 2026-12-03", t)
        self.assertIn("read directly on 2026-12-03", t)
        self.assertIn("shared 2026-12-03", t)


class TestAbsences(unittest.TestCase):
    def test_unquantified_claims_have_no_values(self):
        # FLAG 2: specificity, fitness, kinetics, and the
        # resistance-cocktail result are qualitative only.
        t = note_text()
        for s in ["strong host specificity",
                  "diverse fitness profiles",
                  "competitive infection kinetics",
                  "rapidly overcame"]:
            self.assertIn(s, t)
        self.assertNotRegex(t, r"mixture of \d")
        self.assertNotRegex(t, r"cocktail[^.]*\d+\s+(?:phages|strains)")
        self.assertNotRegex(t, r"rapidly[^.]*\d+\s*(?:hours|days|minutes)")
        for s in ["plaque", "titre", "titer", "MOI", "burst size",
                  "latent period", "adsorption", "replicate",
                  "host range", "sequence identity", "mutations"]:
            self.assertNotIn(s, t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_reading_scope(self):
        # FLAG 3: L1 rests on abstract + introduction only.
        t = note_text()
        self.assertIn("Lane: L1 (peer-reviewed; read firsthand)",
                      t)
        self.assertIn("structured abstract and introduction", t)
        self.assertNotIn("methods and results", t)
        self.assertNotIn("full text", t)
        # Priority is the authors' framing, attributed as such.
        self.assertIn("King and colleagues report the first "
                      "generative design", t)
        self.assertIn("The authors frame this as a blueprint", t)

    def test_interpretive_marking_and_no_assembly_index(self):
        t = note_text()
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("## The finding (as reported in the "
                      "*Science* paper)", t)
        self.assertIn("Viability is not an assembly-index "
                      "measurement, and this note does not treat "
                      "it as one", t)
        self.assertIn("with the failures counted", t)

    def test_scope_limits_stated_plainly(self):
        t = note_text()
        self.assertIn("Scope limits stated plainly", t)
        self.assertIn("one small, well-studied phage", t)
        self.assertIn("not human pathogens", t)
        self.assertIn("nothing here is a tested therapy", t)
        self.assertIn("within one known phage family", t)
        self.assertIn("dual-use governance question", t)

    def test_attribution_and_discovery_route(self):
        t = note_text()
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("Research note prepared by Ari for "
                      "Dean Bordode", t)
        self.assertIn("attributed to the peer-reviewed "
                      "*Science* paper", t)
        # The reel is the route only, not evidence.
        self.assertIn("The reel is the discovery route only; "
                      "claims above rest on the *Science* paper",
                      t)
        self.assertIn("@dr.ameneharabi", t)


if __name__ == "__main__":
    unittest.main()
