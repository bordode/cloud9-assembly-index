"""Worked experiment for papers/cp_baryogenesis/README.md.

What this computes
------------------
The README itself is 273 bytes: a title ("From 2.45% to 87.3 Bits")
and one abstract sentence claiming the 2.45% LHCb CP violation
"represents a minimal Assembly Index (A_CP-c = 2.8 bits)".  It states
no formula, no inputs beyond 2.45%, and never mentions 87.3 again.
The directory's only other text file, main.tex (same title/abstract,
expanded), carries the remaining quantitative claims, so this test
checks README + main.tex together, read from the fetched copies under
../sources/cp_baryogenesis/ (repo-layout path papers/cp_baryogenesis/
tried first): A_CP = 0.0245 -> A_CP-c = 2.80 bits, eta ~ 6e-10
"requires" ~29.2 bits, HAIP threshold A_c > 2 bits, "Sakharov
threshold" 1.5 bits, and A_c = 87.3 bits -> effective A_CP ~ 23.35%.

Since neither file states a derivation, the experiment reimplements
every standard bits-from-a-probability / bits-from-an-asymmetry
conversion the claims could plausibly rest on -- surprisal
-log2(p), binary-entropy deficit 1 - H((1+p)/2), log2(amplitude
count), -log2(eta), and simple HAIP scalings (linear, sqrt, log) --
and checks which, if any, reproduces the printed numbers.  Internal
consistency of the stated numbers is all that is testable here.

What this does NOT show
-----------------------
Anything about LHCb, baryogenesis, or Subhalo 5.  No code, data, or
derivation exists in papers/cp_baryogenesis/ (directory listing:
README.md, main.tex, figures/ with two byte-identical PNGs,
c9_cp_assembly_bridge.png and main_dashboard.png, same blob SHA and
202,987 bytes; main.tex references only the first).  The 2.45%
measurement, its uncertainty/significance, and the 87.3-bit figure
are imported assertions: 87.3 in particular is the null-ensemble A_c
whose batch-1 audit found it depends materially on sample/step
choices (early per-step MI ~7.85 bits is KSG estimator saturation),
so it cannot be treated as a fixed physical constant, and nothing in
this directory recomputes it.  HAIP and the "Sakharov threshold" are
posited, not derived; no amplification formula is given anywhere.
External verification (LHCb result, eta, IllustrisTNG) would need
sources outside this repo directory and is out of scope.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first (test dropped into the repo), sandbox copy second.
_SOURCE_DIRS = [
    Path("papers/cp_baryogenesis"),
    _HERE.parent.parent / "papers" / "cp_baryogenesis",
    _HERE.parent / "sources" / "cp_baryogenesis",
]


def load_source(name):
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        name + " not found in: " + ", ".join(str(d) for d in _SOURCE_DIRS)
    )


def source_dir():
    for directory in _SOURCE_DIRS:
        if (directory / "README.md").is_file():
            return directory
    return None


def binary_entropy(q):
    return -q * math.log2(q) - (1 - q) * math.log2(1 - q)


P_CP = 0.0245        # stated A_CP
A_CPC_CLAIMED = 2.8  # stated bits (README 2.8, main.tex 2.80)
ETA = 6e-10          # stated baryon asymmetry
BITS_ETA_CLAIMED = 29.2
A_C_CLAIMED = 87.3
EFF_CP_CLAIMED = 23.35  # percent


class TestReadmeTexConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source("README.md")
        cls.tex = load_source("main.tex")

    def test_readme_is_title_plus_one_sentence(self):
        # FLAG (incompleteness): the README is 273 bytes -- title and a
        # single abstract sentence.  87.3 appears only in the title,
        # HAIP/eta/29.2/23.35% not at all; the derivation the title
        # promises ("From 2.45% to 87.3 Bits") is in neither file.
        self.assertEqual(len(self.readme.encode("utf-8")), 273)
        self.assertEqual(self.readme.count("87.3"), 1)
        self.assertIn("From 2.45% to 87.3 Bits", self.readme)
        for absent in ("HAIP", "29.2", "23.35", "Subhalo", "eta"):
            self.assertNotIn(absent, self.readme)
            self.assertIn(absent if absent != "eta" else r"\eta", self.tex)

    def test_headline_numbers_agree_between_files(self):
        self.assertIn("2.45%", self.readme)
        self.assertIn(r"2.45\%", self.tex)
        self.assertIn("A_CP-c = 2.8 bits", self.readme)
        self.assertIn("2.80", self.tex)
        self.assertAlmostEqual(2.8, 2.80)  # same value, extra zero only
        self.assertIn("0.0245", self.tex)
        self.assertAlmostEqual(0.0245 * 100, 2.45, places=12)

    def test_no_formula_or_uncertainty_anywhere(self):
        # FLAG (underdetermination): no equation converts 0.0245 to
        # 2.80 bits, eta to 29.2 bits, or 87.3 bits to 23.35%; main.tex
        # has no display math at all, and no uncertainty/significance
        # is stated for 2.45%, 2.8, 29.2, 87.3, or 23.35%.
        self.assertNotIn(r"\begin{equation}", self.tex)
        self.assertNotIn("$$", self.tex)
        for text in (self.readme, self.tex):
            self.assertNotIn("±", text)
            self.assertNotIn(r"\pm", text)
            self.assertNotIn("sigma", text.lower())

    def test_bibliography_file_missing(self):
        # FLAG (broken build): main.tex ends \bibliography{references}
        # but the directory listing has no references.bib (only
        # README.md, main.tex, figures/), so citations cannot resolve;
        # there are also no \cite commands for it to resolve.
        self.assertIn(r"\bibliography{references}", self.tex)
        self.assertNotIn(r"\cite", self.tex)
        directory = source_dir()
        self.assertIsNotNone(directory)
        self.assertFalse((directory / "references.bib").exists())

    def test_figure_reference(self):
        # The one referenced figure name matches the listing; the
        # second PNG (main_dashboard.png) is byte-identical to it
        # (same blob SHA/size in the listing) and unreferenced.
        self.assertIn("figures/c9_cp_assembly_bridge.png", self.tex)
        self.assertNotIn("main_dashboard.png", self.tex)


class TestCpBitsArithmetic(unittest.TestCase):
    def test_surprisal_does_not_give_2p8(self):
        # FLAG (non-reproducing): the standard bits content of a
        # probability p, -log2(p), gives 5.351 bits for p = 0.0245,
        # not 2.8.  Asserted as the true value.
        self.assertAlmostEqual(-math.log2(P_CP), 5.3510744405, places=9)
        self.assertGreater(abs(-math.log2(P_CP) - A_CPC_CLAIMED), 2.5)
        # Conversely -log2(p) = 2.8 would need p = 14.36%, 5.86x the
        # stated asymmetry.
        self.assertAlmostEqual(2 ** -A_CPC_CLAIMED, 0.1435872944, places=9)
        self.assertAlmostEqual(2 ** -A_CPC_CLAIMED / P_CP, 5.8607, places=3)

    def test_entropy_deficit_does_not_give_2p8(self):
        # FLAG (non-reproducing): an asymmetry A_CP splits outcomes
        # (1+A)/2 vs (1-A)/2; the information gained over a fair coin,
        # 1 - H((1+A)/2), is 0.000433 bits -- four orders of magnitude
        # below 2.8.  H itself is 0.99957 bits, also not 2.8 (and a
        # binary outcome can carry at most 1 bit, so no entropy of
        # the decay/no-decay split can reach 2.8).
        q = (1 + P_CP) / 2
        self.assertAlmostEqual(binary_entropy(q), 0.9995669678, places=9)
        self.assertAlmostEqual(1 - binary_entropy(q), 0.0004330322, places=9)
        self.assertLess(binary_entropy(q), 1.0)
        self.assertLess(1 - binary_entropy(q), A_CPC_CLAIMED / 1000)

    def test_only_amplitude_count_reading_reaches_2p8(self):
        # 2.8 bits = log2(6.96) ~ log2(7) = 2.807: consistent ONLY
        # with ~7 equally weighted interfering amplitudes, a count
        # stated nowhere.  main.tex's figure caption describes tree +
        # penguin interference (2 amplitudes -> log2(2) = 1 bit), and
        # the text says the index is "based on the number of
        # interfering decay amplitudes and the entropy of their phase
        # information" without giving either number.  So 2.80 is
        # underdetermined by the stated inputs, not derived from 2.45%.
        self.assertAlmostEqual(2 ** A_CPC_CLAIMED, 6.96440451, places=8)
        self.assertAlmostEqual(math.log2(7), 2.8073549221, places=9)
        self.assertEqual(round(math.log2(7), 1), 2.8)
        self.assertAlmostEqual(math.log2(2), 1.0, places=12)
        tex = load_source("main.tex")
        self.assertIn("tree and penguin amplitude interference", tex)
        self.assertNotIn("seven", tex.lower())
        self.assertIsNone(re.search(r"\b7 amplitudes\b", tex))

    def test_half_surprisal_is_close_but_not_2p8(self):
        # Nearest simple function of 0.0245 alone: -log2(sqrt(p)) =
        # 2.676 bits, still 0.12 bits (4.4%) off 2.80 -- outside the
        # stated 2-decimal precision, so it does not reproduce either.
        self.assertAlmostEqual(-math.log2(math.sqrt(P_CP)),
                               2.6755372203, places=9)
        self.assertGreater(abs(-math.log2(math.sqrt(P_CP)) - 2.80), 0.1)


class TestEtaAndHaipArithmetic(unittest.TestCase):
    def test_eta_bits_do_not_give_29p2(self):
        # FLAG (non-reproducing): -log2(eta) for the stated
        # eta = 6e-10 is 30.634 bits, not "approximately 29.2".
        # 2^-29.2 = 1.62e-9, a factor 2.70 larger than the stated eta;
        # the gap is 1.434 bits.  Asserted as true values.
        self.assertAlmostEqual(-math.log2(ETA), 30.6343184482, places=9)
        self.assertAlmostEqual(2 ** -BITS_ETA_CLAIMED, 1.6215267839e-09,
                               delta=1e-18)
        self.assertAlmostEqual(2 ** -BITS_ETA_CLAIMED / ETA, 2.7025,
                               places=3)
        self.assertAlmostEqual(-math.log2(ETA) - BITS_ETA_CLAIMED,
                               1.4343184482, places=9)

    def test_iteration_count_arithmetic(self):
        # If each "iteration" added the seed 2.8 bits, reaching the
        # claimed 29.2 needs 10.43 iterations (non-integer, unexplained)
        # and reaching the true -log2(eta) needs 10.94 ~ 11, giving
        # 30.8 bits.  Neither count nor an iteration rule is stated.
        self.assertAlmostEqual(BITS_ETA_CLAIMED / A_CPC_CLAIMED,
                               10.4285714286, places=9)
        self.assertAlmostEqual(-math.log2(ETA) / A_CPC_CLAIMED,
                               10.9408, places=3)
        self.assertAlmostEqual(11 * A_CPC_CLAIMED, 30.8, places=12)
        # 87.3 / 29.2 = 2.990 ~ 3 and 87.3 / 2.8 = 31.18: near-integer
        # ratios exist but no relation among 2.8 / 29.2 / 87.3 is
        # stated, so they cannot be checked as claims.
        self.assertAlmostEqual(A_C_CLAIMED / BITS_ETA_CLAIMED,
                               2.9897260274, places=9)
        self.assertAlmostEqual(A_C_CLAIMED / A_CPC_CLAIMED,
                               31.1785714286, places=9)
        self.assertAlmostEqual(A_C_CLAIMED - A_CPC_CLAIMED, 84.5, places=12)

    def test_haip_23p35_not_reproduced_by_simple_scalings(self):
        # FLAG (non-reproducing / no formula): 23.35% is 9.531x the
        # seed 2.45%.  No standard scaling of A_c = 87.3 gives that
        # factor: sqrt(87.3) = 9.343 -> 22.89% (0.46 pp low),
        # log2(87.3) = 6.448 -> 15.80%, ln(87.3) = 4.469 -> 10.95%,
        # linear 87.3x -> 213.9% (impossible: |A_CP| <= 100%), and
        # compounding 1-(1-p)^n = 23.35% needs n = 10.72 (unstated).
        # HAIP is posited with no amplification formula, so 23.35%
        # cannot be recomputed from anything in the directory.
        self.assertAlmostEqual(EFF_CP_CLAIMED / 2.45, 9.5306122449, places=9)
        candidates = {
            "sqrt": 2.45 * math.sqrt(A_C_CLAIMED),
            "log2": 2.45 * math.log2(A_C_CLAIMED),
            "ln": 2.45 * math.log(A_C_CLAIMED),
            "linear": 2.45 * A_C_CLAIMED,
            "ratio_to_seed": 2.45 * A_C_CLAIMED / A_CPC_CLAIMED,
        }
        self.assertAlmostEqual(candidates["sqrt"], 22.8914449085, places=9)
        self.assertAlmostEqual(candidates["log2"], 15.797378, places=5)
        self.assertAlmostEqual(candidates["linear"], 213.885, places=9)
        self.assertGreater(candidates["linear"], 100.0)  # unphysical
        for name, value in candidates.items():
            self.assertGreater(abs(value - EFF_CP_CLAIMED), 0.4, name)
        n = math.log(1 - EFF_CP_CLAIMED / 100) / math.log(1 - P_CP)
        self.assertAlmostEqual(n, 10.7203912845, places=9)
        self.assertNotAlmostEqual(n, round(n), places=1)

    def test_two_unexplained_thresholds(self):
        # FLAG (inconsistency): main.tex uses two different critical
        # values with no relation stated -- "Sakharov threshold of
        # 1.5 bits" and HAIP "A_c > 2 bits".  2.8 crosses both, which
        # is the only checkable part; neither threshold is derived,
        # and the Sakharov conditions as standardly stated contain no
        # bits threshold (external fact, noted not tested).
        tex = load_source("main.tex")
        self.assertIn("Sakharov threshold of $1.5$ bits", tex)
        self.assertIn(r"A$_c > 2$ bits", tex)
        self.assertGreater(A_CPC_CLAIMED, 2.0)
        self.assertGreater(A_CPC_CLAIMED, 1.5)
        self.assertNotEqual(1.5, 2.0)

    def test_87p3_imported_not_computed_here(self):
        # FLAG (provenance/dependence): 87.3 is asserted for both
        # "a Cloud-9 Repository" and "IllustrisTNG Subhalo 5" -- the
        # same number for two different systems, with no computation,
        # data, or citation in the directory.  Per the batch-1 audit
        # it is a null-ensemble estimate sensitive to sample/step
        # choices (KSG saturation ~7.85 bits/step early), so every
        # downstream number (23.35%, the "heritage" chain) inherits
        # that dependence; nothing here pins it down.
        tex = load_source("main.tex")
        self.assertEqual(tex.count("87.3"), 5)  # title, abstract, HAIP x2 (incl. caveat), Subhalo
        self.assertIn(r"A$_c = 87.3$ bits", tex)
        self.assertIn("87.3-bit heritage of IllustrisTNG Subhalo 5", tex)
        directory = source_dir()
        names = sorted(p.name for p in directory.iterdir())
        # Sandbox copy holds the two text files (+ empty figures/);
        # in repo layout figures/ holds the PNGs.  Either way: no
        # code and no data file that could compute 87.3.
        self.assertIn("README.md", names)
        self.assertIn("main.tex", names)
        self.assertFalse([n for n in names
                          if n.endswith((".py", ".json", ".csv", ".npz"))])


if __name__ == "__main__":
    unittest.main()
