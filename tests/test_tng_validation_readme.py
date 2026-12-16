"""Worked experiment for docs/README_TNG_VALIDATION.md.

What this computes
------------------
Checks the quantitative claims in the Cloud-9 TNG100-1 validation
README for internal consistency, against the README itself and the
most relevant TNG script actually fetched from research/,
research/tng_gas_metallicity_fetcher.py.  Both files are read
repo-layout first (../docs/..., ../research/... relative to this test
file, i.e. tests/ at the repo root) with fallback to the fetched
copies under ../sources/tng-validation/ preserving repo-relative
paths.  The research/ directory listing (91 entries) and
research/validation/ listing (3 entries) fetched 2026-12-16 are
recorded in the TNG_SCRIPTS_IN_RESEARCH constant below and, when
present, cross-checked against ../sources/tng-validation/
research_listing.txt.

Checked: the stated parameters (14-18 kpc shell, N_HALOS=2000,
Z_THRESHOLD=0.5, N_BOOTSTRAP=10000, snapshot 99, n > 500 for 3
sigma), shell geometry, the Z-score status thresholds and their
one-sided normal p-values, what overdensity n=500/2000 can actually
detect, the metallicity threshold in absolute units using the
fetcher's own solar normalisation (0.0127), the fetcher's sample cap
(20 per page x 5 pages) against the n > 500 requirement, and --
plainly labelled as toys, with invented data -- the statistic
substrate a suite like this needs: count Z-scores, a seeded
bootstrap null, Pearson correlation, and a two-sample KS statistic,
all reimplemented here in stdlib only.  No repo code is run.

What this does NOT show
-----------------------
Anything about IllustrisTNG, SDSS, or whether a 14-18 kpc shell
overdensity, a sub-solar metallicity suppression, or K-dwarf
convergence actually exists.  External TNG data needs an API key
and network access and cannot be fetched here, and the README
reports no run at all: no observed shell count, Z-score, p-value,
or status from any execution appears in it.  The script the README
tells the reader to run, tng_validation_suite.py, is absent from
the fetched research/ and research/validation/ listings, so its
shell statistic, bootstrap null, and K-dwarf test cannot be
checked; the one TNG script fetched in full
(tng_gas_metallicity_fetcher.py) implements none of those.  Other
TNG-named research/ scripts were identified by name/size only --
a GitHub 429 stopped further fetching -- so nothing is claimed
about their contents.  Toy statistics below validate arithmetic,
not cosmology.
"""

import math
import random
import re
import statistics
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README in <repo>/docs/,
# scripts in <repo>/research/.  Sandbox fallback: fetched copies under
# ../sources/tng-validation/ with the same repo-relative paths.
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "tng-validation"]
README_REL = Path("docs") / "README_TNG_VALIDATION.md"
FETCHER_REL = Path("research") / "tng_gas_metallicity_fetcher.py"

# TNG-named entries in the research/ listing fetched 2026-12-16
# (91 entries total; research/validation/ held only
# C9-2026-COSMO-005_subhalo_validation.json, README.md, and
# nulls-caveat-87-3-bits.md).  Sizes in bytes as listed.
TNG_SCRIPTS_IN_RESEARCH = {
    "research/c9_tng_bridge_integration.py": 9710,
    "research/c9_tng_merger_extraction.py": 19827,
    "research/c9_tng_spectral_notebook_compact.ipynb": 20090,
    "research/tng_assembly_certified_randomness.py": 63779,
    "research/tng_gas_metallicity_fetcher.py": 3380,
    "research/tng_magnetic_ac_extension.py": 17329,
}


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def status_for_z(z):
    """README 'Interpreting Results' table, boundaries as printed."""
    if z < 2.0:
        return "NULL"
    if z < 3.0:
        return "SUGGESTIVE"
    return "SIGNIFICANT"


def one_sided_p(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def pearson(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x)
                    * sum((b - my) ** 2 for b in y))
    return num / den


def ks_statistic(a, b):
    return max(abs(sum(v <= t for v in a) / len(a)
                   - sum(v <= t for v in b) / len(b))
               for t in sorted(set(a + b)))


class TestTngValidationReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.fetcher = load_source(FETCHER_REL)

    # -- stated parameters ----------------------------------------------

    def test_stated_parameters(self):
        self.assertIn("TNG100-1 snapshot 99 (z=0)", self.readme)
        self.assertIn("SHELL_KPC = (14.0, 18.0)", self.readme)
        self.assertIn("N_HALOS = 2000", self.readme)
        self.assertIn("Z_THRESHOLD = 0.5", self.readme)
        self.assertIn("N_BOOTSTRAP = 10000", self.readme)
        self.assertIn("n > 500", self.readme)
        self.assertIn("n_halos=2000", self.readme)  # Quick Start agrees
        # Shell width 4 kpc, midpoint 16 kpc (25% fractional width).
        self.assertEqual(18.0 - 14.0, 4.0)
        self.assertEqual((14.0 + 18.0) / 2, 16.0)
        self.assertAlmostEqual(4.0 / 16.0, 0.25, places=9)

    def test_shell_geometry(self):
        # Volume of the 14-18 kpc spherical shell; pure geometry,
        # no halo data.  The shell is 52.9% of the r<18 kpc sphere
        # by volume and 112.5% of the r<14 kpc interior volume, so a
        # uniform-density null would put most r<18 objects in it --
        # any overdensity test lives or dies on its null model,
        # which the README never states.
        vol = 4.0 / 3.0 * math.pi * (18.0 ** 3 - 14.0 ** 3)
        self.assertAlmostEqual(vol, 12934.984, places=3)
        self.assertAlmostEqual((18 ** 3 - 14 ** 3) / 18 ** 3,
                               0.529492, places=6)
        self.assertAlmostEqual((18 ** 3 - 14 ** 3) / 14 ** 3,
                               1.125364, places=6)
        self.assertNotIn("null model", self.readme.lower())
        self.assertNotIn("expected", self.readme.lower())

    def test_three_questions_one_statistic(self):
        for q in ("Shell overdensity", "Metallicity filter (Exp 5)",
                  "K-dwarf convergence"):
            self.assertIn(q, self.readme)
        # FLAG (coverage gap): three validation questions, but the
        # stats output carries a single Z-score/p-value/status, and
        # the 4-panel dashboard (metallicity, radial distribution,
        # mass-metallicity scatter, spatial projection) has no
        # K-dwarf / stellar-type panel.  No statistic, threshold, or
        # stellar-type definition for questions 2 and 3 is stated
        # anywhere in the README.
        self.assertIn("n_halos, Z-score, p-value, status", self.readme)
        panels = ("metallicity, radial distribution, "
                  "mass-metallicity scatter, spatial projection")
        self.assertIn(panels, self.readme)
        self.assertEqual(panels.count(",") + 1, 4)
        self.assertNotIn("K-dwarf", panels)
        self.assertEqual(self.readme.count("K-dwarf"), 1)

    # -- status thresholds / significance arithmetic --------------------

    def test_status_thresholds_and_p_values(self):
        self.assertIn("| < 2.0 | NULL |", self.readme)
        self.assertIn("SUGGESTIVE", self.readme)
        self.assertIn("SIGNIFICANT", self.readme)
        # Boundaries as printed: 2.0 is SUGGESTIVE (not NULL),
        # 3.0 is SIGNIFICANT.
        self.assertEqual(status_for_z(1.999), "NULL")
        self.assertEqual(status_for_z(2.0), "SUGGESTIVE")
        self.assertEqual(status_for_z(2.999), "SUGGESTIVE")
        self.assertEqual(status_for_z(3.0), "SIGNIFICANT")
        self.assertEqual(status_for_z(-1.0), "NULL")
        # One-sided normal p at the thresholds.
        self.assertAlmostEqual(one_sided_p(2.0), 0.022750, places=6)
        self.assertAlmostEqual(one_sided_p(3.0), 0.001350, places=6)
        self.assertAlmostEqual(one_sided_p(0.0), 0.5, places=9)

    def test_count_zscore_toy(self):
        # TOY (invented counts, Poisson null): the substrate the
        # suite would need.  Expected 500 in shell: 560 observed is
        # Z=2.68 SUGGESTIVE, 568 is Z=3.04 SIGNIFICANT -- i.e. the
        # 3-sigma line at this n is a 13.6% excess, not any excess.
        for obs, z, status in ((500, 0.0, "NULL"),
                               (560, 2.683282, "SUGGESTIVE"),
                               (568, 3.041052, "SIGNIFICANT")):
            got = (obs - 500) / math.sqrt(500)
            self.assertAlmostEqual(got, z, places=6)
            self.assertEqual(status_for_z(got), status)
        self.assertAlmostEqual(568 / 500 - 1, 0.136, places=9)

    def test_n_over_500_claim_needs_effect_size(self):
        # FLAG (claim as printed does not reproduce): "needs n > 500
        # ... to reach 3 sigma" states a sample-size threshold with
        # no effect size.  Poisson arithmetic: Z = delta*sqrt(n),
        # so n=500 reaches 3 sigma only for a >=13.4% overdensity;
        # a 1% overdensity at n=501 gives Z=0.22, and even the full
        # N_HALOS=2000 needs a 6.7% overdensity.  n alone guarantees
        # nothing.
        self.assertAlmostEqual(3 / math.sqrt(500), 0.134164, places=6)
        self.assertAlmostEqual(3 / math.sqrt(2000), 0.067082, places=6)
        self.assertAlmostEqual(0.01 * math.sqrt(501), 0.223830, places=6)
        self.assertEqual(status_for_z(0.01 * math.sqrt(501)), "NULL")

    def test_nhalos_vs_shell_requirement(self):
        # N_HALOS=2000 total fetched vs n > 500 needed *in the
        # shell*: the shell (before the Z < 0.5 filter) must retain
        # over 25% of all fetched halos.  The README gives no shell
        # fraction, radial range fetched, or filter retention, so
        # whether 2000 suffices is underivable from the README.
        self.assertAlmostEqual(500 / 2000, 0.25, places=9)
        # Illustrative: 30% in shell x 50% passing Z filter = 300,
        # below the stated 500 floor.
        self.assertEqual(2000 * 0.30 * 0.50, 300.0)
        self.assertLess(300, 500)

    def test_bootstrap_resolution(self):
        # N_BOOTSTRAP=10000: finest nonzero p is ~1e-4, and the
        # Monte Carlo SE at the 3-sigma p=0.00135 is 0.000367,
        # 27% relative -- a borderline SIGNIFICANT call from this
        # bootstrap carries large simulation noise.  No seed is
        # stated in the README, so runs would not reproduce exactly.
        self.assertAlmostEqual(1 / 10001, 9.999e-05, places=8)
        p = one_sided_p(3.0)
        se = math.sqrt(p * (1 - p) / 10000)
        self.assertAlmostEqual(se, 0.000367, places=6)
        self.assertAlmostEqual(se / p, 0.272, places=3)
        self.assertNotIn("seed", self.readme.lower())

    def test_bootstrap_null_toy(self):
        # TOY (invented data, seeded): binomial null, n=2000,
        # shell fraction 0.25, observed 560 in shell.  Analytic
        # mean 500, sd 19.36, Z=3.10; the seeded simulation must
        # land near those and be exactly reproducible.
        def run():
            rng = random.Random(42)
            counts = [sum(rng.random() < 0.25 for _ in range(2000))
                      for _ in range(2000)]
            return (statistics.fmean(counts), statistics.pstdev(counts),
                    sum(c >= 560 for c in counts) / len(counts))
        mean, sd, p = run()
        self.assertAlmostEqual(mean, 500.1365, places=4)
        self.assertAlmostEqual(sd, 19.216, places=3)
        self.assertAlmostEqual(p, 0.0025, places=9)
        self.assertAlmostEqual(math.sqrt(2000 * 0.25 * 0.75),
                               19.364917, places=6)
        self.assertAlmostEqual((560 - 500) / 19.364917, 3.098387,
                               places=6)
        self.assertEqual(run(), (mean, sd, p))  # seeded: reproducible

    # -- metallicity threshold ------------------------------------------

    def test_metallicity_threshold_units(self):
        self.assertIn("Z < 0.5", self.readme)
        # The fetcher normalises by solar Z = 0.0127, so 0.5 solar
        # is 0.00635 in absolute TNG metallicity units.
        self.assertIn("/0.0127", self.fetcher)
        self.assertAlmostEqual(0.5 * 0.0127, 0.00635, places=9)
        # FLAG (unit ambiguity): Z_THRESHOLD = 0.5 carries no unit
        # in the README.  Read as an absolute metallicity it would
        # be 39.4x solar and pass essentially every halo; read as
        # solar units (as the "Z < 0.5 Z_sun" prose implies) the
        # cutoff is 0.00635.  Which one the absent suite applies
        # cannot be checked.
        self.assertAlmostEqual(0.5 / 0.0127, 39.370079, places=6)
        self.assertNotIn("0.0127", self.readme)
        self.assertNotIn("0.00635", self.readme)

    # -- the fetched TNG script vs the README ---------------------------

    def test_fetcher_matches_sim_and_snapshot(self):
        self.assertIn("TNG100-1/snapshots/99/subhalos/", self.fetcher)
        self.assertIn("'sim': 'TNG100-1'", self.fetcher)
        self.assertIn("'snapshot': 99", self.fetcher)
        self.assertIn("https://www.tng-project.org/api/", self.fetcher)

    def test_fetcher_sample_cap_vs_requirement(self):
        # FLAG (sample size): the fetcher pages limit=20 for
        # target_pages=5, and writes only rows with gasmetallicity
        # > 0 -- at most 100 records, one fifth of the README's
        # n > 500 shell floor and 1/20 of N_HALOS=2000, before any
        # shell or metallicity selection.  At n=100 a 3-sigma
        # Poisson excess needs a 30% overdensity.
        self.assertIn("'limit': 20", self.fetcher)
        self.assertIn("'target_pages': 5", self.fetcher)
        self.assertIn("if zg > 0:", self.fetcher)
        self.assertEqual(20 * 5, 100)
        self.assertAlmostEqual(100 / 500, 0.2, places=9)
        self.assertAlmostEqual(3 / math.sqrt(100), 0.3, places=9)

    def test_fetcher_gas_vs_stellar_metallicity(self):
        # FLAG (field mismatch): README Purpose promises "stellar
        # metallicities"; the fetcher's headline field is
        # gasmetallicity ('field': 'gasmetallicity', metallicity=zg,
        # means/medians over gas values).  starmetallicity is stored
        # per record but never summarised or thresholded.
        self.assertIn("stellar metallicities", self.readme)
        self.assertIn("'field': 'gasmetallicity'", self.fetcher)
        self.assertIn("'metallicity': zg", self.fetcher)
        self.assertIn("starmetallicity", self.fetcher)
        self.assertNotIn("starmetallicity') or 0.0) / 0.0127",
                         self.fetcher)
        # Extra selection the README never mentions: sfr > 0 and
        # mass_stars > 0.01 (units unstated in either file).
        self.assertIn("'sfr__gt': 0.0", self.fetcher)
        self.assertIn("'mass_stars__gt': 0.01", self.fetcher)
        self.assertNotIn("sfr", self.readme.lower())

    def test_fetcher_implements_no_validation(self):
        # The fetched script is a paginated metallicity cache
        # builder: no shell, radius/position, bootstrap, Z-score,
        # p-value, or K-dwarf logic at all.
        low = self.fetcher.lower()
        for token in ("shell", "bootstrap", "kpc", "radius",
                      "z-score", "zscore", "p-value", "k-dwarf",
                      "14.0", "18.0", "2000", "10000"):
            self.assertNotIn(token, low)
        for token in ("tng_gas_state.json", "tng_gas_records.jsonl",
                      "tng_gas_metallicity_cache.json"):
            self.assertIn(token, self.fetcher)
        # None of the README's outputs is produced by this script.
        for token in ("tng_validation.png", "tng_validation_stats.json",
                      "all_experiments_summary.json"):
            self.assertIn(token, self.readme)
            self.assertNotIn(token, self.fetcher)

    def test_suite_script_and_outputs_absent_from_listings(self):
        # FLAG (absent referenced files): the Quick Start runs
        # tng_validation_suite.py / run_tng_validation_suite, but
        # no such file appears among the TNG-named research/
        # entries (or anywhere in the 91-entry research/ listing
        # or the 3-entry research/validation/ listing fetched
        # 2026-12-16), and the README gives no path for it.  The
        # two output files likewise appear in neither listing.
        self.assertIn("python tng_validation_suite.py", self.readme)
        self.assertIn("from tng_validation_suite import "
                      "run_tng_validation_suite", self.readme)
        self.assertNotIn("research/tng_validation_suite.py",
                         TNG_SCRIPTS_IN_RESEARCH)
        listing = (_HERE.parent / "sources" / "tng-validation"
                   / "research_listing.txt")
        if listing.is_file():
            names = listing.read_text(encoding="utf-8")
            self.assertEqual(len(names.strip().splitlines()), 91)
            for path in TNG_SCRIPTS_IN_RESEARCH:
                self.assertIn(path, names)
            for absent in ("tng_validation_suite.py",
                           "tng_validation.png",
                           "tng_validation_stats.json",
                           "all_experiments_summary.json"):
                self.assertNotIn(absent, names)

    def test_no_results_reported(self):
        # FLAG (validation claimed vs planned): "Production-grade
        # pipeline" / "READY FOR PRODUCTION" / "preprint-ready",
        # yet no executed result is reported -- no numeric Z-score,
        # p-value, shell count, or status outcome anywhere, and
        # the status line itself says it still requires an API key
        # and network access.  As documented, this is a plan, not
        # a validation result.
        self.assertIn("Production-grade pipeline", self.readme)
        self.assertIn("READY FOR PRODUCTION", self.readme)
        self.assertIn("Requires TNG API key and network access",
                      self.readme)
        self.assertIn("preprint-ready", self.readme)
        self.assertIsNone(re.search(r"Z-score\s*[:=]\s*[0-9]", self.readme))
        self.assertIsNone(re.search(r"p-value\s*[:=]\s*[0-9]", self.readme))
        self.assertIsNone(re.search(r"n_shell|n_in_shell|observed",
                                    self.readme))

    # -- requirements / integration snippet -----------------------------

    def test_requirements_vs_fetcher_imports(self):
        for req in ("Python 3.9+", "- numpy", "- matplotlib",
                    "- requests"):
            self.assertIn(req, self.readme)
        # Fetcher imports requests + numpy (plus stdlib os/json/
        # time); matplotlib is needed only by the absent suite's
        # dashboard, so that requirement is unverifiable here.
        self.assertIn("import os, json, time, requests, "
                      "numpy as np", self.fetcher)
        self.assertNotIn("matplotlib", self.fetcher)
        self.assertIn("https://www.tng-project.org/data/", self.readme)

    def test_integration_snippet_assumptions(self):
        # The snippet opens all_experiments_summary.json for reading
        # first, so it crashes if that file does not already exist,
        # and summary.append(tng) assumes its JSON is a list.  No
        # existence check, schema, or dedup on re-runs is shown;
        # each run appends another entry.
        self.assertIn('open("all_experiments_summary.json", "r")',
                      self.readme)
        self.assertIn("summary.append(tng)", self.readme)
        self.assertNotIn("exists", self.readme)
        # In-memory simulation of the documented append semantics:
        summary = [{"n_halos": 2000, "status": "NULL"}]
        summary.append({"n_halos": 2000, "status": "NULL"})
        self.assertEqual(len(summary), 2)  # duplicates accumulate

    def test_citation_block(self):
        self.assertIn("@software{cloud9_tng_2026,", self.readme)
        self.assertIn("year = {2026}", self.readme)
        self.assertIn("version = {1.0}", self.readme)
        self.assertIn("IllustrisTNG snapshot 99 shell validation",
                      self.readme)

    # -- statistic substrate toys (invented data, labelled) -------------

    def test_pearson_correlation_toy(self):
        # TOY: mass-metallicity-style scatter substrate.  Known
        # values only; no TNG data involved.
        self.assertAlmostEqual(
            pearson([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]),
            0.774597, places=6)
        self.assertAlmostEqual(pearson([1, 2, 3], [3, 2, 1]), -1.0,
                               places=9)
        self.assertAlmostEqual(pearson([1, 2, 3, 4], [1, 2, 3, 4]),
                               1.0, places=9)
        self.assertAlmostEqual(pearson([1, 2, 3, 4], [2, 1, 1, 2]),
                               0.0, places=9)

    def test_ks_statistic_toy(self):
        # TOY: two-sample KS substrate for comparing metallicity /
        # radial distributions between selections.
        self.assertEqual(ks_statistic([1, 2, 3, 4], [1, 2, 3, 4]), 0.0)
        self.assertEqual(ks_statistic([1, 2], [3, 4]), 1.0)
        self.assertAlmostEqual(ks_statistic([1, 2, 3, 4],
                                            [2, 3, 4, 5]), 0.25,
                               places=9)


if __name__ == "__main__":
    unittest.main()
