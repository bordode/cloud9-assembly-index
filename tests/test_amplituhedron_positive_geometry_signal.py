"""Worked-experiment tests for Cloud-9 note #21:
docs/amplituhedron-positive-geometry-signal.md
("The amplituhedron: scattering assembled from geometry, not spacetime").

What this computes
------------------
- Labelled toys for the note's qualitative mechanisms, since the note states
  no amplitude formula or numeric result to recompute:
  * positivity as joining rule -- all ordered 2x2 minors of a Vandermonde-like
    matrix are positive exactly when the parameters are increasing, and a
    single swap breaks positivity (positive-Grassmannian flavour);
  * boundary structure -- face counts of an n-simplex (C(n+1, k+1) k-faces,
    n+1 facets), recomputed combinatorially;
  * boundary poles -- the canonical-form toy 1/(x(1-x)) = 1/x + 1/(1-x) is
    smooth in the interior of (0, 1) and singular only at the two boundary
    points, with residues +1 / -1 there;
  * diagram-count growth -- pairings (2n-1)!! and Catalan numbers grow
    factorially/exponentially, the qualitative backdrop to the note's
    "hundreds of pages of Feynman diagrams ... one geometric object";
  * the compression ratio implied by "hundreds of pages" -> 1 object, as a
    range (200:1 to 900:1), because the note gives no exact page count.
- Internal arithmetic the note does state: arXiv YYMM prefixes (1312 =
  Dec 2013, consistent with "introduced in 2013-2014" and 2014 journal
  papers), Hoffman 2023 nine years after 2014, note/reel date agreement
  (2026-11-29 = 29 November 2026), source-bullet counts.
- Framing guards exactly as written: L2 lane, established-within-scope vs
  interpretive Cloud-9 reading, planar N=4 SYM scope (not Standard Model,
  not gravity), "spacetime is doomed" as slogan not settled result, Hoffman
  marked as his own view, no assembly index measured, nothing supporting
  consciousness claims, reel as discovery route only, attribution lines.
- Absence findings, asserted plainly: no amplitude value/formula, no exact
  diagram or page count with order/denominator, no experimental data, and
  no Cloud-9 assembly-index number appear in the note.

What this does NOT show
-----------------------
- It does not verify the amplituhedron theorem, any scattering amplitude,
  or that locality/unitarity emerge in planar N=4 SYM; the toys illustrate
  positivity, boundaries, and counting growth only.
- It does not verify the cited papers, DOIs, or Hoffman's article offline;
  it checks only that the citations are present, distinct, and internally
  date-consistent.
- It does not show spacetime is non-fundamental, and neither, per the note,
  does the amplituhedron result by itself.
- Deterministic, standard library only, no network.
"""

import math
import re
import unittest
from fractions import Fraction
from pathlib import Path

NOTE_NAME = "amplituhedron-positive-geometry-signal.md"


def load_note():
    here = Path(__file__).resolve().parent
    for candidate in (here / ".." / "docs" / NOTE_NAME,
                      here / ".." / "sources" / NOTE_NAME):
        candidate = candidate.resolve()
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    raise FileNotFoundError(
        f"{NOTE_NAME} not found under ../docs or ../sources relative to {here}")


NOTE = load_note()


class TestPositiveGeometryToys(unittest.TestCase):
    def test_positivity_minors_positive_iff_ordered(self):
        # Toy: matrix [[1,1,1,1],[t1,t2,t3,t4]]; 2x2 minor (i,j) = tj - ti.
        def minors(ts):
            return [ts[j] - ts[i] for i in range(len(ts))
                    for j in range(i + 1, len(ts))]

        ordered = [Fraction(1), Fraction(2), Fraction(5), Fraction(9)]
        ms = minors(ordered)
        self.assertEqual(len(ms), 6)  # C(4,2)
        self.assertTrue(all(m > 0 for m in ms))
        swapped = [Fraction(1), Fraction(5), Fraction(2), Fraction(9)]
        self.assertTrue(any(m < 0 for m in minors(swapped)))
        # Note's joining-rule wording for this mechanism:
        self.assertIn("joining rules (positivity)", NOTE)
        self.assertIn("parts (external particle data)", NOTE)

    def test_simplex_face_counts(self):
        # Toy: an n-simplex has C(n+1, k+1) faces of dimension k; facets n+1.
        for n in range(1, 7):
            facets = math.comb(n + 1, n)  # k = n-1
            self.assertEqual(facets, n + 1)
            total = sum(math.comb(n + 1, k + 1) for k in range(n + 1))
            self.assertEqual(total, 2 ** (n + 1) - 1)
        # Triangle (n=2): 3 vertices, 3 edges, 1 face; Euler V-E+F = 1 (disk).
        self.assertEqual(3 - 3 + 1, 1)
        self.assertIn("boundary structure of one geometric object", NOTE)
        self.assertIn("a whole whose faces encode the physical properties", NOTE)

    def test_canonical_form_toy_poles_only_at_boundary(self):
        # Toy: 1/(x(1-x)) = 1/x + 1/(1-x) on (0,1); residues +1 at 0, -1 at 1
        # (for dx/(x(1-x)) written as dx/x - dx/(x-1)); interior is finite.
        for x in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            lhs = 1 / (x * (1 - x))
            rhs = 1 / x + 1 / (1 - x)
            self.assertEqual(lhs, rhs)
            self.assertTrue(math.isfinite(float(lhs)))
        # Blow-up approaching either boundary, symmetric about x = 1/2.
        near = [1 / (x * (1 - x)) for x in
                (Fraction(1, 2), Fraction(1, 10), Fraction(1, 100))]
        self.assertTrue(near[0] < near[1] < near[2])
        self.assertEqual(1 / (Fraction(1, 10) * Fraction(9, 10)),
                         1 / (Fraction(9, 10) * Fraction(1, 10)))
        self.assertIn('whose "volume" (canonical form) computes scattering '
                      "amplitudes", NOTE)
        self.assertIn("emerge from the geometry's boundary structure rather "
                      "than being put in by hand", NOTE)

    def test_diagram_count_growth_toy(self):
        # Toy counting backdrop (not in the note): pairings (2n-1)!! and
        # Catalan numbers both outgrow any fixed page budget quickly.
        double_fact = [math.prod(range(1, 2 * n, 2)) for n in range(1, 7)]
        self.assertEqual(double_fact, [1, 3, 15, 105, 945, 10395])
        catalan = [math.comb(2 * n, n) // (n + 1) for n in range(1, 8)]
        self.assertEqual(catalan, [1, 2, 5, 14, 42, 132, 429])
        self.assertTrue(all(b > a for a, b in zip(double_fact, double_fact[1:])))
        self.assertIn("hundreds of pages of Feynman diagrams", NOTE)

    def test_hundreds_of_pages_compression_is_a_range_not_a_number(self):
        # FLAG: "hundreds of pages" has no exact count, amplitude, loop order,
        # or source in the note, so no exact compression ratio reproduces;
        # only the 200:1..900:1 range implied by the wording can be asserted.
        self.assertIn("collapses into the boundary structure of one geometric "
                      "object", NOTE)
        lo, hi = 200 / 1, 900 / 1
        self.assertEqual((lo, hi), (200.0, 900.0))
        self.assertIsNone(re.search(r"\b\d{3,}\s+pages\b", NOTE))
        self.assertIsNone(re.search(r"\b\d+\s+(Feynman\s+)?diagrams\b", NOTE))


class TestStatedNumbersAndDates(unittest.TestCase):
    def test_arxiv_prefixes_match_introduction_window(self):
        # arXiv YYMM: 1312.2007 and 1312.7878 both decode to Dec 2013,
        # inside "introduced ... in 2013-2014", journal papers 2014.
        ids = re.findall(r"arXiv:(\d{4})\.(\d{4})", NOTE)
        self.assertEqual(ids, [("1312", "2007"), ("1312", "7878")])
        for yymm, _ in ids:
            year, month = 2000 + int(yymm[:2]), int(yymm[2:])
            self.assertEqual((year, month), (2013, 12))
        self.assertIn("introduced the amplituhedron in 2013–2014", NOTE)
        # "(2014)" x4: two citation years + JHEP10(2014)/JHEP12(2014) in DOIs.
        self.assertEqual(NOTE.count("(2014)"), 4)

    def test_hoffman_and_note_date_arithmetic(self):
        self.assertEqual(2023 - 2014, 9)   # Hoffman piece 9 years later
        self.assertEqual(2026 - 2014, 12)  # note 12 years after the papers
        self.assertIn("Hoffman D. D. (2023)", NOTE)
        self.assertIn("Research note — 2026-11-29", NOTE)
        self.assertIn("Instagram reel, 29 November 2026", NOTE)

    def test_sources_block_counts_and_identifiers(self):
        sources = NOTE.split("## Sources")[1].split("## Attribution")[0]
        bullets = [ln for ln in sources.splitlines() if ln.startswith("- ")]
        self.assertEqual(len(bullets), 4)
        dois = re.findall(r"doi:(\S+)", sources)
        self.assertEqual(dois, ["10.1007/JHEP10(2014)030",
                                "10.1007/JHEP12(2014)182"])
        self.assertEqual(len(set(dois)), 2)
        self.assertIn("*Journal of High Energy Physics* 10:030", sources)
        self.assertIn("*Journal of High Energy Physics* 12:182", sources)
        self.assertIn("*Timing & Time Perception* 12(2)", sources)
        # FLAG: Hoffman's citation carries no DOI/arXiv id in the note, so it
        # cannot be identifier-checked the way the two JHEP papers can.
        hoffman = [b for b in bullets if b.startswith("- Hoffman")][0]
        self.assertNotIn("doi:", hoffman)
        self.assertNotIn("arXiv:", hoffman)

    def test_n_equals_4_scope_consistency(self):
        # N=4 stated in header, finding, and source scope; never N= anything
        # else, and the theory is always the planar one.
        self.assertGreaterEqual(NOTE.count("N=4"), 3)
        self.assertIsNone(re.search(r"N=[^4\s]", NOTE))
        self.assertIn("planar N=4 supersymmetric Yang–Mills theory", NOTE)
        self.assertIn("scope: planar N=4 SYM", NOTE)
        self.assertIn("in the planar limit, not the Standard Model and not "
                      "gravity", NOTE)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_interpretive_marking(self):
        self.assertIn("Lane: L2 (speculative reading built on an established "
                      "mathematical result)", NOTE)
        self.assertIn("## The finding (established, within scope)", NOTE)
        self.assertIn("## The Cloud-9 reading (interpretive)", NOTE)
        self.assertIn("the Cloud-9 reading is interpretive", NOTE)
        self.assertIn("established within its stated scope", NOTE)

    def test_scope_limits_not_overclaimed(self):
        self.assertIn("no reference to spacetime or Hilbert space in the "
                      "formulation", NOTE)
        self.assertIn("spacetime-based locality *can* be emergent in at least "
                      "one consistent quantum field theory", NOTE)
        self.assertIn("it does not by itself show that spacetime is "
                      "non-fundamental in nature", NOTE)
        self.assertIn("a special, highly symmetric theory", NOTE)
        self.assertIn("peer-reviewed (*Journal of High Energy Physics*, 2014)",
                      NOTE)

    def test_hoffman_and_slogan_cautions(self):
        self.assertIn('"spacetime is doomed" is a research slogan', NOTE)
        self.assertIn("not a settled experimental result", NOTE)
        self.assertIn("his own conscious-realism view, not a conclusion of "
                      "the amplituhedron papers", NOTE)
        self.assertIn("Donald Hoffman's wider claims are his own view, marked "
                      "as such", NOTE)
        self.assertIn("is not presented as established physics", NOTE)

    def test_cloud9_limits_and_attribution(self):
        self.assertIn("The amplituhedron does not measure a Cloud-9 assembly "
                      "index", NOTE)
        self.assertIn("nothing here supports claims about consciousness", NOTE)
        self.assertIn("where the physics stops and interpretation begins", NOTE)
        self.assertIn("Cloud-9 Research Collective. Research note prepared by "
                      "Ari for Dean Bordode.", NOTE)
        self.assertIn("Scientific claims are attributed to Arkani-Hamed and "
                      "Trnka", NOTE)
        self.assertIn("Giants Shoulder (@giantsshoulder)", NOTE)
        self.assertIn("The reel is the discovery route only; scientific claims "
                      "rest on the papers above.", NOTE)
        self.assertIn("credited as the discovery route only", NOTE)


class TestAbsenceFindings(unittest.TestCase):
    def test_no_recomputable_amplitude_or_assembly_number(self):
        # Finding: the note is qualitative -- no amplitude formula/value, no
        # assembly-index number, no experimental measurement to recompute.
        self.assertIsNone(re.search(r"assembly index (of|=|is) [\d.]", NOTE))
        self.assertIsNone(re.search(r"\b\d+(\.\d+)?\s*(GeV|TeV|eV|sigma|%)\b",
                                    NOTE))
        self.assertNotIn("measured", NOTE.lower().replace(
            "does not measure", ""))
        # The only percentages/ratios a reader could extract are absent too.
        self.assertNotIn("%", NOTE)


if __name__ == "__main__":
    unittest.main()
