"""Worked experiment for research/senescent-cells-raman/README.md.

What this computes
------------------
Checks the senescent-cell Raman "barcode" research note
(2026-10-11) against the only file actually in
research/senescent-cells-raman/ on master as fetched 2026-12-16:
README.md itself (3,440 bytes, git blob
63f2727bac68dc6fa4a578542d7e963be38d2e28; the directory listing
held that one file and nothing else -- no data, code, spectra, or
paper PDF ships with the note).  The README is read repo-layout
first (../research/senescent-cells-raman/ relative to this test
file, i.e. tests/ at the repo root), then the sandbox mirror
../repo-layout/research/senescent-cells-raman/, then the fetched
copy under ../sources/senescent-cells-raman/.

The note is qualitative: it states no Raman peak positions, laser
wavelength, sample sizes, classifier features, or performance
metrics.  So what can be recomputed is (a) its own stated
quantities -- mouse ages, the 2-tissue x 2-age design, note vs
paper dates, relative-link path arithmetic -- and (b) clearly
labelled TOY substrate arithmetic with invented inputs: Raman
Stokes/anti-Stokes shift conversion (cm^-1 <-> nm <-> eV),
excitation-independence of a Raman shift, binary-barcode capacity
and Hamming distance, and the Bayes/confusion-matrix arithmetic a
"barcode identifies senescent cells" claim would need before it
means anything at a given prevalence.  The rest is
internal-consistency and scope guards: established vs interpretive
separation, preclinical/no-device caveats, and the press-summary
provenance the note itself declares.  No repo code is run (none
ships); no network.

What this does NOT show
-----------------------
Anything about senescent cells, RamanOmics, or the Zhang et al.
*Nature Aging* paper.  By the note's own statement it is compiled
from press reporting (Earth.com, phys.org, MIT coverage), not from
the paper, and the paper is not in this package -- so the lipid
signature, the shared-across-organs claim, the tissue-specific
programs, authorship/affiliation, and the NIH-network statement
are all UNVERIFIED here, only checked for internal consistency.
The canonical entry (docs/senescent-cells-raman-barcode.md) and
the index (docs/research-notes.json) the header links to are
outside this package and were not fetched; only the link path
arithmetic is checked.  Toy Raman/barcode/classifier numbers use
invented inputs and validate arithmetic, not biology.

Flags found (asserted at their true values below, not fudged):
  * NO QUANTITATIVE BARCODE CLAIM IS CHECKABLE: the note gives no
    peak wavenumbers, lipid species, feature count, cell/animal
    counts, accuracy/AUC/sensitivity/specificity, or uncertainty.
    "Machine learning combined the signals into a 'barcode' that
    identifies senescent cells optically" cannot be reproduced or
    falsified from anything shipped (see
    test_no_quantitative_performance_claims_ship).
  * ABSOLUTE DETECTION CLAIMS REST ON PRESS SUMMARIES: "can only
    be identified by staining or processing that destroys the
    cells" and "senescent cells cannot be measured in a person
    without a biopsy that destroys the tissue" are stated without
    qualification or per-claim citation, in a note whose header
    says verify against the paper before citing.
  * SCOPE TENSION, HUMAN vs MOUSE: the demonstrated system ran on
    mouse tissue sections ("mouse tissue sections only, and no
    device has been built"), yet the value paragraph speaks of
    checking senolytic drugs "in a given patient" and a future
    endoscope "inside a living body" -- prospective, not shown.
    "Non-destructive" here means the tissue section/cells survive
    the reading, not that a living person was measured.
  * INCOMPLETE CITATION: Sources gives "Zhang et al.", journal and
    date only -- no paper title, DOI, volume, or pages -- so the
    primary source cannot be located from this note alone.
  * CANONICAL/INDEX CLAIMS UNVERIFIED IN-PACKAGE: the header says
    this folder "mirrors" a canonical entry indexed in
    docs/research-notes.json; neither target ships here, so
    mirror-fidelity and indexing cannot be checked from this
    package (link paths themselves resolve correctly).
"""

import datetime
import math
import re
import unittest
from pathlib import Path, PurePosixPath

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "senescent-cells-raman"
_CANDIDATES = [
    _HERE.parent / _REL,                              # repo layout
    _HERE.parent / "repo-layout" / _REL,              # sandbox mirror
    _HERE.parent / "sources" / "senescent-cells-raman",  # fetched copy
]

# Directory listing of research/senescent-cells-raman/ fetched
# 2026-12-16: README.md was the sole file (audit claim confirmed).
DIR_LISTING = {"README.md": 3440}
README_BLOB_SHA = "63f2727bac68dc6fa4a578542d7e963be38d2e28"


def load_bytes(name):
    for root in _CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(name)


def raman_shift_cm1(excitation_nm, scattered_nm):
    """Stokes shift (cm^-1) from excitation/scattered wavelengths."""
    return 1e7 * (1.0 / excitation_nm - 1.0 / scattered_nm)


def scattered_nm(excitation_nm, shift_cm1):
    """Scattered wavelength (nm) for a signed Raman shift."""
    return 1.0 / (1.0 / excitation_nm - shift_cm1 / 1e7)


def ppv(sensitivity, specificity, prevalence):
    return (sensitivity * prevalence
            / (sensitivity * prevalence
               + (1.0 - specificity) * (1.0 - prevalence)))


class TestSenescentCellsRamanReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = load_bytes("README.md")
        cls.readme = cls.raw.decode("utf-8")
        cls.established = cls.readme.split(
            "## The Cloud-9 reading")[0]
        cls.interpretive = cls.readme.split(
            "## The Cloud-9 reading")[1].split("## Sources")[0]

    # -- package identity / provenance ----------------------------------

    def test_sole_file_and_exact_size(self):
        # Audit said README.md is the only file in the directory;
        # the fetched listing confirmed it (one entry, 3,440 B).
        # The staged copy must be that file verbatim, so its size
        # is pinned; if data/code is ever added beside it, this
        # guard is the prompt to extend the tests to cover it.
        self.assertEqual(DIR_LISTING, {"README.md": 3440})
        self.assertEqual(len(self.raw), 3440)
        self.assertTrue(self.readme.startswith(
            '# Senescent cells: a light-read barcode for the '
            '"zombie cells"'))
        # 491 words: a short qualitative note, not a data package.
        self.assertEqual(len(self.readme.split()), 491)

    def test_press_summary_provenance_is_declared_twice(self):
        # The note's own honesty frame, header and Sources alike:
        # press reporting, verify against the paper before citing.
        # Guard against a silent upgrade to primary-source status.
        for phrase in ("summarized from press reporting",
                       "Earth.com, phys.org, MIT coverage",
                       "verify against the paper itself before citing",
                       "Compiled from press summaries",
                       "verify against the paper before citing"):
            self.assertIn(phrase, self.readme)
        self.assertEqual(
            self.readme.lower().count("verify against the paper"), 2)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.readme)

    def test_canonical_link_paths_resolve_but_targets_unshipped(self):
        # From research/senescent-cells-raman/README.md, ../../
        # lands at the repo root, so both header links point where
        # their link text says.  FLAG: neither target is in this
        # package, so "canonical entry", "indexed in", and
        # "mirrors the study" are unverified here -- path
        # arithmetic only.
        base = PurePosixPath("research/senescent-cells-raman")
        for target in ("docs/senescent-cells-raman-barcode.md",
                       "docs/research-notes.json"):
            link = "../../" + target
            self.assertIn(f"[`{target}`]({link})", self.readme)
            resolved = PurePosixPath(
                *base.parts, *PurePosixPath(link).parts)
            parts = []
            for part in resolved.parts:
                if part == "..":
                    parts.pop()
                else:
                    parts.append(part)
            self.assertEqual("/".join(parts), target)
        self.assertIn("Canonical signal entry", self.readme)
        self.assertIn("mirrors the study into the main research "
                      "collection", self.readme)

    def test_section_order_and_interpretive_separation(self):
        order = [self.readme.index(h) for h in (
            "## The finding (established)",
            "## The Cloud-9 reading (interpretive)",
            "## Sources")]
        self.assertEqual(order, sorted(order))
        # The analogies and the precautionary gloss live only in
        # the interpretive section, never in the established one.
        for phrase in ("OP 313", "FRB 20240304B",
                       "precautionary principle",
                       "Measurement without destruction"):
            self.assertIn(phrase, self.interpretive)
            self.assertNotIn(phrase, self.established)

    # -- stated quantities, recomputed -----------------------------------

    def test_dates_note_follows_paper_by_20_days(self):
        self.assertIn("Research note — 2026-10-11", self.readme)
        # Paper date stated identically in finding and Sources.
        self.assertEqual(self.readme.count("September 21, 2026"), 2)
        self.assertIn("*Nature Aging* (September 21, 2026)",
                      self.readme)
        gap = (datetime.date(2026, 10, 11)
               - datetime.date(2026, 9, 21)).days
        self.assertEqual(gap, 20)

    def test_mouse_age_arithmetic(self):
        ages = [int(a) for a in
                re.findall(r"\((\d+)-month\)", self.readme)]
        self.assertEqual(ages, [2, 26])  # young, then old
        young, old = ages
        self.assertEqual(old / young, 13.0)   # 13x older
        self.assertEqual(old - young, 24)     # 24 months apart
        self.assertAlmostEqual(old / 12, 2.166667, places=6)
        self.assertIn("young (2-month) and old (26-month) mice",
                      self.readme)

    def test_two_by_two_design_and_tissue_programs(self):
        # Stated design: skin + lung, young + old = 4 tissue/age
        # combinations; one signature shared across both organs,
        # plus a distinct aging program per tissue (not swapped).
        tissues = ("skin", "lung")
        self.assertEqual(len(tissues) * 2, 4)  # x young/old
        self.assertIn("skin and lung tissue", self.readme)
        self.assertIn("recurring lipid-associated Raman signature",
                      self.readme)
        self.assertIn("shared across both organs", self.readme)
        self.assertIn("tissue-specific aging programs", self.readme)
        self.assertIn("immune activity and inflammation in lung",
                      self.readme)
        self.assertIn("structure and repair in skin", self.readme)
        self.assertNotIn("inflammation in skin", self.readme)
        self.assertNotIn("repair in lung", self.readme)

    def test_platform_composition_three_modalities_same_cells(self):
        # RamanOmics = Raman microscopy + single-cell gene
        # expression + spatial gene expression, from the same cells.
        self.assertIn("Their platform, RamanOmics, combines Raman "
                      "microscopy", self.readme)
        self.assertIn("with single-cell and spatial gene-expression "
                      "measurements from the same cells", self.readme)
        self.assertEqual(self.readme.count("RamanOmics"), 2)
        self.assertIn("reads the chemical composition of cells from "
                      "how they scatter light", self.readme)

    def test_senescence_background_claims_present(self):
        # Background as stated (unverified here, press-sourced):
        # arrested but alive, accumulates, harmful in excess yet
        # with normal roles -- both halves must stay together.
        for phrase in ('nicknamed "zombie cells"',
                       "stop dividing but do not die",
                       "accumulate in tissues with age",
                       "osteoarthritis and type 2 diabetes",
                       "not purely harmful",
                       "embryonic development and wound healing"):
            self.assertIn(phrase, self.established)

    def test_destructive_vs_nondestructive_contrast(self):
        # The note's central contrast, as worded.  FLAG: "can
        # only" / "cannot ... without" are absolute claims resting
        # on the declared press summaries, with no per-claim
        # citation; asserted as present, not as verified.
        self.assertIn("proteins such as p16 and p21", self.readme)
        self.assertIn("can only be identified by staining or "
                      "processing that destroys the cells",
                      self.readme)
        self.assertIn("RNA sequencing consumes them", self.readme)
        self.assertIn("senescent cells cannot be measured in a "
                      "person without a biopsy that destroys the "
                      "tissue", self.readme)
        self.assertIn("non-destructive alternative", self.readme)
        self.assertIn("leaving the tissue intact", self.readme)

    def test_preclinical_scope_and_prospective_human_use(self):
        # Scope guards: mouse sections, no device, imagined future
        # endoscope.  FLAG (scope tension): the same paragraph
        # projects patient-level drug checking; that is prospective
        # and must not be read as demonstrated in a person.
        for phrase in ("The work is preclinical",
                       "mouse tissue sections only",
                       "no device has been built",
                       "imagines a future endoscope",
                       "inside a living body",
                       "whether they actually work in a given patient"):
            self.assertIn(phrase, self.readme)
        # No human-subject result is claimed anywhere.
        for absent in ("patients were", "clinical trial",
                       "in vivo", "human tissue", "volunteers"):
            self.assertNotIn(absent, self.readme)

    def test_attribution_and_network_statement(self):
        # As stated (press-sourced, unverified here): senior
        # author, affiliation, NIH network, statement provenance.
        self.assertIn("Senior author Jeon Woong Kang (MIT's Laser "
                      "Biomedical Research Center)", self.readme)
        self.assertIn("part of the NIH Cellular Senescence Network",
                      self.readme)
        self.assertIn("Jeon Woong Kang statements, via Earth.com "
                      "reporting", self.readme)
        self.assertIn("An MIT team has developed", self.readme)

    def test_citation_is_incomplete_flag(self):
        # FLAG: Sources cannot locate the paper by itself -- first
        # author, journal, date; no title, DOI, volume, or pages.
        sources = self.readme.split("## Sources")[1]
        self.assertIn("Zhang et al., *Nature Aging* "
                      "(September 21, 2026)", sources)
        self.assertIsNone(re.search(r"10\.\d{4,}/", sources))
        self.assertNotIn("doi", sources.lower())
        self.assertIsNone(re.search(r"\bvol\.|\bpp\.\b|pages",
                                    sources.lower()))
        # Exactly two source bullets, both press-mediated.
        bullets = [ln for ln in sources.splitlines()
                   if ln.startswith("- ")]
        self.assertEqual(len(bullets), 2)

    def test_no_quantitative_performance_claims_ship(self):
        # FLAG (headline): nothing quantitative about the barcode
        # ships -- no peaks, wavelengths, counts, or metrics -- so
        # "identifies senescent cells optically" is uncheckable
        # from this package.  Assert the absence plainly.
        self.assertIn('a "barcode" that identifies senescent cells '
                      "optically", self.readme)
        for pattern in (r"\d\s*%", r"\bAUC\b", r"\baccuracy\b",
                        r"\bsensitivity\b", r"\bspecificity\b",
                        r"\bp\s*[<=]", r"\bn\s*=\s*\d",
                        r"cm\^-1|cm⁻¹|wavenumber", r"\d+\s*nm\b",
                        r"\blipid species\b"):
            self.assertIsNone(re.search(pattern, self.readme),
                              pattern)
        # "barcode" x5 includes the canonical-entry filename.
        self.assertEqual(self.readme.lower().count("barcode"), 5)

    def test_no_code_data_or_reproduce_instructions(self):
        # Sole-file package: no scripts, data files, or commands
        # to rerun; the only .json named is the external index.
        self.assertNotIn("```", self.readme)
        for absent in (".py", ".csv", ".ipynb", "python",
                       "pip install"):
            self.assertNotIn(absent, self.readme)
        self.assertEqual(re.findall(r"[\w./-]+\.json", self.readme),
                         ["docs/research-notes.json",
                          "../../docs/research-notes.json"])

    def test_frb_designation_parses_as_a_date(self):
        # Interpretive-section analogy only; the one checkable
        # detail is that FRB 20240304B embeds a valid calendar
        # date, 2024-03-04.  No dispersion measure is stated, so
        # nothing about the burst itself can be recomputed.
        m = re.search(r"FRB (\d{4})(\d{2})(\d{2})([A-Z])",
                      self.interpretive)
        self.assertIsNotNone(m)
        self.assertEqual(
            datetime.date(int(m.group(1)), int(m.group(2)),
                          int(m.group(3))),
            datetime.date(2024, 3, 4))
        self.assertEqual(m.group(4), "B")
        self.assertIn("OP 313's dimming", self.interpretive)

    # -- toy substrate arithmetic (invented inputs, labelled) ------------

    def test_toy_raman_stokes_shift_roundtrip(self):
        # TOY: a lipid C-H stretch near 2,850 cm^-1 under common
        # 532 nm excitation scatters at ~627.08 nm (red-shifted:
        # the photon loses energy to the vibration).  The README
        # states no peak or wavelength; this only pins the
        # conversion a real spectrum would be read with.
        lam = scattered_nm(532, 2850)
        self.assertAlmostEqual(lam, 627.0775, places=4)
        self.assertGreater(lam, 532)
        self.assertAlmostEqual(raman_shift_cm1(532, lam), 2850,
                               places=6)
        # Fingerprint-region example: 1,000 cm^-1 -> 561.89 nm.
        self.assertAlmostEqual(scattered_nm(532, 1000), 561.8927,
                               places=4)

    def test_toy_raman_antistokes_and_photon_energy(self):
        # TOY: the anti-Stokes partner of a 2,850 cm^-1 mode sits
        # at ~461.96 nm (blue-shifted), symmetric in wavenumber,
        # not in wavelength: 532-461.96 != 627.08-532.
        anti = scattered_nm(532, -2850)
        self.assertAlmostEqual(anti, 461.9579, places=4)
        self.assertAlmostEqual(raman_shift_cm1(532, anti), -2850,
                               places=6)
        stokes = scattered_nm(532, 2850)
        self.assertNotAlmostEqual(532 - anti, stokes - 532,
                                  places=1)
        # Vibrational energy: 2,850 cm^-1 = 0.3534 eV, exactly the
        # excitation-minus-scattered photon energy difference.
        self.assertAlmostEqual(2850 * 1.239841984e-4, 0.353355,
                               places=6)
        self.assertAlmostEqual(
            1239.841984 / 532 - 1239.841984 / stokes, 0.353355,
            places=6)

    def test_toy_raman_shift_is_excitation_independent(self):
        # TOY: the same 1,000 cm^-1 mode appears at different
        # scattered wavelengths under 488/532/785 nm excitation
        # but at the same wavenumber shift -- why a Raman
        # "barcode" is a pattern in cm^-1, not in nm.
        expected = {488: 513.0362, 532: 561.8927, 785: 851.8719}
        for excitation, lam in expected.items():
            got = scattered_nm(excitation, 1000)
            self.assertAlmostEqual(got, lam, places=4)
            self.assertAlmostEqual(
                raman_shift_cm1(excitation, got), 1000, places=6)

    def test_toy_barcode_capacity_and_hamming_distance(self):
        # TOY: k independent binary spectral features distinguish
        # at most 2^k patterns; 10 features are needed to label
        # 1,000 states.  The README gives no feature count, so
        # the real barcode's capacity is unknown -- this bounds
        # what any such claim would have to specify.
        self.assertEqual([2 ** k for k in (1, 2, 4, 8, 10)],
                         [2, 4, 16, 256, 1024])
        self.assertEqual(math.ceil(math.log2(1000)), 10)
        # Two codewords differing in 2 positions tolerate detection
        # of a single flipped feature but not its correction
        # (needs distance >= 3): barcode robustness is a design
        # quantity the note does not state.
        a, b = "101101", "100111"
        distance = sum(x != y for x, y in zip(a, b))
        self.assertEqual(distance, 2)
        self.assertEqual((distance - 1) // 2, 0)  # correctable

    def test_toy_classifier_ppv_depends_on_prevalence(self):
        # TOY: even a hypothetical 95%-sensitive, 95%-specific
        # optical barcode is mostly wrong when senescent cells are
        # 1% of those scanned (PPV 16.1%), and only reaches 50% at
        # 5% prevalence.  Without the sensitivity/specificity/
        # prevalence the README omits, "identifies" has no
        # operational meaning -- the point of this check.
        self.assertAlmostEqual(ppv(0.95, 0.95, 0.01), 0.161017,
                               places=6)
        self.assertAlmostEqual(ppv(0.95, 0.95, 0.05), 0.5,
                               places=9)
        self.assertAlmostEqual(ppv(0.95, 0.95, 0.10), 0.678571,
                               places=6)
        self.assertAlmostEqual(ppv(0.95, 0.95, 0.50), 0.95,
                               places=9)

    def test_toy_confusion_matrix_counts(self):
        # TOY: 1,000 cells, 10% senescent, 95% sensitivity, 90%
        # specificity -> TP 95, FN 5, FP 90, TN 810; PPV 51.4%,
        # NPV 99.4%.  Counts must close on the scanned total --
        # the bookkeeping a real barcode validation would report.
        total, prevalence = 1000, 0.10
        positives = total * prevalence
        tp = positives * 0.95
        fn = positives - tp
        tn = (total - positives) * 0.90
        fp = (total - positives) - tn
        self.assertEqual((tp, fn, fp, tn), (95, 5, 90, 810))
        self.assertEqual(tp + fn + fp + tn, total)
        self.assertAlmostEqual(tp / (tp + fp), 0.513514, places=6)
        self.assertAlmostEqual(tn / (tn + fn), 0.993865, places=6)
        self.assertAlmostEqual(ppv(0.95, 0.90, prevalence),
                               tp / (tp + fp), places=12)


if __name__ == "__main__":
    unittest.main()
