"""Worked experiment + guards for docs/consciousness-theories-distinguishability-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): Seth & Bayne, Nature Reviews Neuroscience (2022),
23(7), 439-452, DOI 10.1038/s41583-022-00587-4, read 2026-12-03;
four prominent theory families; three explanatory-target
contrasts; three developments needed (specificity,
comprehensiveness, measurement); the comprehensiveness scope
lists; and Phi defined qualitatively as irreducible integrated
information.  Recomputes: the 14-page span; the family count and
the C(4,2)=6 rival pairs distinguishability would have to cover
(labelled combinatorial toy -- the note states no pairwise test);
the 2^3=8 target-pole combinations implied by three binary
contrasts (labelled toy, not a claim in the note); the scope-list
counts; and the 2022 -> 2026-12-03 chronology.  Files resolve
repo-layout first (parents[1]/docs/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether any theory of consciousness is correct, or whether any
biological or artificial system is conscious.  Inner-state
questions stay open: observable behaviour / reportability is
distinguished from verified experience throughout, exactly as
the note distinguishes detecting contents "without assuming
reportability" from determining which systems are conscious at
all.  The note is a review reporting no new data; it states no
sample size, effect size, Phi value or formula, named measure,
or distinguishability metric, so none can be recomputed -- the
tests assert those absences plainly.  No assembly index is
computed, and assembly index is not treated as evidence for Phi
or vice versa.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 "FOUR" IS A GROUPING, NOT A NATURAL COUNT: the third
    family joins two named approaches ("re-entry and predictive
    processing theories"); split, the list names five approaches.
    Four is Seth & Bayne's organization, as the note says
    ("They organize the landscape into four"), not a census.
  * FLAG 2 PROLIFERATION UNQUANTIFIED: "Theories have
    proliferated rather than being ruled out" carries no total
    theory count, no ruled-out count, and no time rate; "four
    prominent" is not a denominator, so no proliferation or
    elimination rate follows from the note.
  * FLAG 3 PHI AND MEASUREMENT WITHOUT NUMBERS: Phi has no
    value, formula, units, or variant count ("many variations");
    "trustworthy measures" names no measure and no diagnostic
    sensitivity / specificity.  Neither Phi nor distinguishability can be
    computed or checked from the note alone.
  * FLAG 4 VERSION PROVENANCE: the argument was read in the
    accepted manuscript, the published version via its PubMed
    record -- so the L1 lane rests on that pairing, not on a
    full read of the published text.  The note states this
    plainly; the flag is that it bounds verification.
Clean: 439-452 = 14 pages, four-family / three-development /
three-contrast counts as listed, scope-list counts, 2022 ->
2026-12-03 chronology, and framing (L1 lane, interpretive
marking, reel as discovery route only, no-new-data limit).
"""

import itertools
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "consciousness-theories-distinguishability-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

YEAR = 2022
VOLUME, ISSUE = 23, 7
PAGE_FIRST, PAGE_LAST = 439, 452
N_FAMILIES = 4
N_DEVELOPMENTS = 3
N_CONTRASTS = 3

FAMILIES = ["higher-order theories",
            "global workspace theories",
            "re-entry and predictive processing theories",
            "integrated information theory"]


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["Seth and Bayne", "Nature Reviews Neuroscience",
                  "(2022)", "23(7), 439–452",
                  "10.1038/s41583-022-00587-4",
                  "Research note — 2026-12-03",
                  "four prominent approaches",
                  "three developments needed",
                  "whether they can be empirically distinguished"]:
            self.assertIn(s, t)

    def test_page_span_is_fourteen(self):
        self.assertEqual(PAGE_LAST - PAGE_FIRST + 1, 14)
        self.assertGreater(VOLUME, 0)
        self.assertTrue(1 <= ISSUE <= 12)

    def test_four_families_as_listed_and_six_rival_pairs_toy(self):
        t = note_text()
        for fam in FAMILIES:
            self.assertIn(fam, t)
        self.assertEqual(len(FAMILIES), N_FAMILIES)
        # Labelled toy: pairwise distinguishability among four
        # families means six rival pairs; the note states no
        # pairwise test, outcome, or metric for any of them.
        pairs = list(itertools.combinations(FAMILIES, 2))
        self.assertEqual(len(pairs), 6)
        self.assertNotRegex(t, r"\b6\s+(?:pairs|comparisons)\b")

    def test_flag1_third_family_joins_two_approaches(self):
        # FLAG 1: split on the joining "and", five approaches are
        # named.  Four holds only under the authors' grouping,
        # which the note attributes ("They organize ... into").
        named = ["higher-order", "global workspace", "re-entry",
                 "predictive processing",
                 "integrated information"]
        self.assertEqual(len(named), 5)
        self.assertIn("re-entry and predictive processing "
                      "theories", note_text())
        self.assertIn("They organize the landscape into four",
                      note_text())

    def test_three_explanatory_target_contrasts_toy(self):
        t = note_text()
        contrasts = [("global states", "local contents"),
                     ("phenomenal character", "functional role"),
                     ("why a content is conscious",
                      "why it has the character it does")]
        for a, b in contrasts:
            self.assertIn(a, t)
            self.assertIn(b, t)
        self.assertEqual(len(contrasts), N_CONTRASTS)
        # Labelled toy: three binary contrasts have 2^3 = 8 pole
        # combinations -- an illustration of "talk past each
        # other", not a taxonomy the note asserts.
        self.assertEqual(2 ** N_CONTRASTS, 8)
        self.assertIn("talk past each other", t)
        self.assertNotIn("eight combinations", t)

    def test_three_developments_in_order(self):
        t = note_text()
        marks = [t.index("First, specificity"),
                 t.index("Second, comprehensiveness"),
                 t.index("Third, measurement")]
        self.assertEqual(marks, sorted(marks))
        self.assertEqual(len(marks), N_DEVELOPMENTS)
        # Specificity must cover phenomenal, not only functional,
        # properties: behaviour/function alone is not experience.
        self.assertIn("accounting for phenomenal properties, "
                      "not only functional ones", t)

    def test_comprehensiveness_scope_list_counts(self):
        t = note_text()
        # Baseline plus three scope lists, counted as written:
        # 4 contents, 4 states, 3 kinds of system.
        contents = ["affect", "temporality", "volition", "thought"]
        states = ["dreaming", "meditation",
                  "disorders of consciousness",
                  "the psychedelic state"]
        systems = ["infants", "non-human animals",
                   "artificial systems"]
        for item in contents + states + systems:
            self.assertIn(item, t)
        self.assertEqual((len(contents), len(states),
                          len(systems)), (4, 4, 3))
        self.assertEqual(len(contents) + len(states)
                         + len(systems), 11)
        self.assertIn("beyond visual perception in waking adult "
                      "humans", t)
        # Scope is not a verdict: listing artificial systems as
        # in-scope does not assert any is conscious.
        self.assertNotRegex(
            t, r"artificial systems? (?:is|are) conscious")

    def test_measurement_two_tasks_report_vs_experience(self):
        t = note_text()
        # Two distinct tasks: contents without assuming
        # reportability, and which systems are conscious at all.
        # Observable report is not equated with experience.
        self.assertIn("detecting conscious contents without "
                      "assuming reportability", t)
        self.assertIn("determining which creatures or systems "
                      "are conscious at all", t)
        self.assertIn("a measure that assumes the functional "
                      "profile it is meant to test cannot settle "
                      "whether a system", t)

    def test_chronology_review_to_note(self):
        # 2022 review, note/read date 2026-12-03: roughly four
        # years later (exact 2022 month not stated in the note).
        self.assertEqual(2026 - YEAR, 4)
        t = note_text()
        self.assertIn("read directly on 2026-12-03", t)
        self.assertIn("shared 2026-12-03", t)
        self.assertNotRegex(t, r"\(2022\)[^\n]*\b(?:January|"
                               r"February|March|April|May|June|"
                               r"July|August|September|October|"
                               r"November|December)\b")


class TestAbsencesAndFlags(unittest.TestCase):
    def test_flag2_proliferation_has_no_counts(self):
        t = note_text()
        self.assertIn("Theories have proliferated rather than "
                      "being ruled out", t)
        # No total, ruled-out count, or rate: "four prominent"
        # cannot serve as a denominator.
        self.assertNotRegex(t, r"\b\d+\s+theories\b")
        self.assertNotRegex(t, r"\b\d+\s+(?:ruled out|eliminated)\b")
        self.assertNotRegex(t, r"per (?:year|decade)")

    def test_flag3_phi_qualitative_no_value_or_formula(self):
        t = note_text()
        self.assertIn("defines Φ as the amount of information "
                      "specified by a system that is irreducible",
                      t)
        self.assertIn("many variations calculated differently "
                      "under different assumptions", t)
        # No Phi value, equation, units, or variant count.
        self.assertNotRegex(t, r"Φ\s*[=<>]\s*\d")
        self.assertNotRegex(t, r"\b\d+\s+variations\b")
        self.assertNotIn("bits", t)

    def test_flag3_no_named_measure_or_accuracy(self):
        t = note_text()
        self.assertIn("trustworthy measures of consciousness", t)
        # "Specificity" in the note is the first development
        # (fine-grained models), not diagnostic specificity.
        self.assertIn("First, specificity: computational models", t)
        for s in ["sensitivity", "diagnostic specificity",
                  "accuracy", "false positive", "threshold"]:
            self.assertNotIn(s, t)

    def test_no_new_data_no_empirical_quantities(self):
        t = note_text()
        self.assertIn("it reports no new data", t)
        self.assertIn("reports no new empirical data", t)
        for s in ["participants", "p <", "p =", "effect size",
                  "sample size", "confidence interval"]:
            self.assertNotIn(s, t)

    def test_flag4_accepted_manuscript_provenance(self):
        # FLAG 4: argument read in accepted manuscript; published
        # version via PubMed record.  Stated plainly in the note,
        # and it bounds what "read directly" covers.
        t = note_text()
        self.assertIn("published version via PubMed record; "
                      "accepted manuscript read for the argument", t)
        self.assertIn("PubMed record and accepted manuscript "
                      "read directly 2026-12-03", t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_interpretive_and_no_assembly_index_limit(self):
        t = note_text()
        self.assertIn("Lane: L1 (peer-reviewed synthesis; the "
                      "distinguishability caution is the authors' "
                      "assessment of the field)", t)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("## The finding (established synthesis)", t)
        # Assembly index and Phi kept as different quantities;
        # neither is evidence for the other, no index computed.
        self.assertIn("These are different quantities, and this "
                      "note does not treat one as evidence for "
                      "the other", t)
        self.assertIn("when distinguishability is unproven", t)
        self.assertNotRegex(t, r"assembly index (?:is|of|=)\s*\d")

    def test_adversarial_collaboration_and_attribution(self):
        t = note_text()
        self.assertIn("Adversarial collaborations — rival "
                      "proponents agreeing in advance how an "
                      "outcome would favour one theory over "
                      "another", t)
        self.assertIn("Cloud-9 Research Collective. Research "
                      "note prepared by Ari for Dean Bordode", t)
        self.assertIn("Scientific claims are attributed to the "
                      "peer-reviewed review", t)
        # Reel is discovery route only, not evidence.
        self.assertIn("The reel is the discovery route only; "
                      "claims above rest on the review", t)
        self.assertIn("@byloganbright", t)
        self.assertIn("DgKfHxwCzdI", t)


if __name__ == "__main__":
    unittest.main()
