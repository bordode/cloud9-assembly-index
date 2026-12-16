"""Worked experiment for research/validation/README.md.

What this computes
------------------
Checks the quantitative claims in the Cloud-9 subhalo validation
report (entry C9-2026-COSMO-005, 2026-08-26) against the two other
files actually in research/validation/ on master as fetched
2026-12-16: C9-2026-COSMO-005_subhalo_validation.json and
nulls-caveat-87-3-bits.md.  The directory held exactly those three
files.  Files are read repo-layout first (../research/validation/
relative to this test file, i.e. tests/ at the repo root), then the
sandbox mirror ../repo-layout/research/validation/, then the fetched
copies under ../sources/validation/.

Checked: the synthetic-null z arithmetic from the stated mean/std,
empirical-tail conventions at N=100, the Gaussian tail the README
correctly refuses to claim, scenario-table arithmetic, the TNG
individual-subhalo mean/std/median recomputed from the seven listed
values, the KS D=1 claim from the disjoint ranges, and -- plainly
labelled as toys, with invented data -- the substrate statistics
(standardized distance, empirical exceedance, KS statistic, seeded
bootstrap of a mean).  No repo code is run; no network.

What this does NOT show
-----------------------
Anything about Cloud-9, IllustrisTNG, or Lambda-CDM.  The raw
N=100 synthetic ensemble (research/null-ensemble/
cloud9_null_ensemble_v3.json, outside this directory) was not
fetched, so the ensemble mean/std/median/range, Shapiro p=0.0019
and bootstrap CI [7.91, 9.63] cannot be recomputed here -- only
their downstream arithmetic can.  Likewise the 95.97-bit CDM null
in the caveat file is, by that file's own statement, not in the
repo.  Toy statistics validate arithmetic, not cosmology.

Flags found (asserted at their true values below, not fudged):
  * ID COLLISION, now four-way: this COSMO-005 is the subhalo
    validation report, audit_score 0.94, layer 1, clusters [1,3,5],
    dated 2026-08-26.  Batch 4 found three other COSMO-005 entries
    scoring 0.81 / 0.93 / 0.83.  0.94 matches none of them; this is
    a fourth distinct entry under the same ID, and no file in this
    directory mentions the others.
  * TNG z=1011.53 does not reproduce from any stated inputs (see
    test_tng_z_does_not_reproduce).
  * JSON TNG mean/std (0.0529/0.0871) do not reproduce from the
    seven listed subhalo values (0.0501 / 0.0895 population).
  * JSON empirical_p_value 0.0 and KS p 0.0 are impossible exact
    values at finite N (README itself states the right caveat).
  * README section 5 / reproduce commands name two .py scripts
    absent from the fetched directory listing.
  * All seven JSON mass_msun values are 0.0 despite a stated
    1e10-5e11 Msun mass range (placeholder, not data).
"""

import json
import math
import random
import statistics
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "validation"
_CANDIDATES = [
    _HERE.parent / _REL,                       # repo layout
    _HERE.parent / "repo-layout" / _REL,       # sandbox mirror
    _HERE.parent / "sources" / "validation",   # fetched copies
]

# Directory listing of research/validation/ fetched 2026-12-16.
DIR_LISTING = {
    "C9-2026-COSMO-005_subhalo_validation.json": 3800,
    "README.md": 6388,
    "nulls-caveat-87-3-bits.md": 2075,
}
# Batch-4 COSMO-005 collision scores (docs README / top-5 JSON /
# research/cosmo-005 entry), for the collision check.
OTHER_COSMO005_SCORES = (0.81, 0.93, 0.83)


def load(name):
    for root in _CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(name)


def zscore(x, mean, std):
    return (x - mean) / std


def ks_statistic(a, b):
    return max(abs(sum(v <= t for v in a) / len(a)
                   - sum(v <= t for v in b) / len(b))
               for t in sorted(set(a + b)))


class TestValidationReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load("README.md")
        cls.caveat = load("nulls-caveat-87-3-bits.md")
        cls.data = json.loads(
            load("C9-2026-COSMO-005_subhalo_validation.json"))
        cls.synth = cls.data["synthetic_null"]
        cls.tng = cls.data["tng_subhalo_comparison"]
        cls.cloud9 = cls.data["cloud9_measurement"]["ac_bits"]

    # -- identity / collision -------------------------------------------

    def test_identity_and_cosmo005_collision(self):
        self.assertIn("`C9-2026-COSMO-005`", self.readme)
        self.assertEqual(self.data["entry_id"], "C9-2026-COSMO-005")
        self.assertEqual(self.data["date"], "2026-08-26")
        self.assertIn("Subhalo Validation", self.data["title"])
        # FLAG (four-way ID collision): audit 0.94, layer 1,
        # clusters [1,3,5] matches NONE of the three other
        # COSMO-005 entries batch 4 found (0.81/0.93/0.83).  This
        # validation report is a fourth distinct entry reusing the
        # ID; nothing here acknowledges the others.
        self.assertEqual(self.data["audit_score"], 0.94)
        self.assertEqual(self.data["layer"], 1)
        self.assertEqual(self.data["clusters"], [1, 3, 5])
        for other in OTHER_COSMO005_SCORES:
            self.assertNotEqual(self.data["audit_score"], other)
        self.assertNotIn("0.81", self.readme)
        self.assertNotIn("0.93", self.readme)

    def test_status_language_is_honest(self):
        # The README's own framing: synthetic comparison, not a
        # discovery claim, temporal validation pending, TNG radial
        # comparison invalid.  Guard against silent upgrades.
        for phrase in ("not a discovery claim",
                       "not yet validated against real IllustrisTNG",
                       "Invalid comparison",
                       "Pending",
                       "not scientifically interpretable"):
            self.assertIn(phrase, self.readme)
        self.assertIn("UNTESTED",
                      self.data["honest_significance"]
                      ["against_tng_lcdm"]["statement"])

    # -- synthetic null arithmetic ---------------------------------------

    def test_synthetic_z_reproduces(self):
        self.assertEqual(self.cloud9, 87.3)
        self.assertEqual(self.synth["n_halos"], 100)
        z = zscore(self.cloud9, self.synth["mean_ac_bits"],
                   self.synth["std_ac_bits"])
        # (87.3 - 58.0622) / 3.3906 = 8.62319... -> stated 8.6233
        # (JSON) / 8.62 (README) both reproduce.
        self.assertAlmostEqual(z, 8.623194, places=6)
        self.assertAlmostEqual(z, self.synth["z_score_vs_cloud9"],
                               places=3)
        self.assertIn("z = 8.62", self.readme)
        # Rounded README inputs (58.06, 3.39) give 8.625, still 8.62
        # at the printed precision's neighbour -- rounding is benign.
        self.assertAlmostEqual(zscore(87.3, 58.06, 3.39),
                               8.625369, places=6)

    def test_synthetic_summary_internal_consistency(self):
        s = self.synth
        self.assertLess(s["min_ac_bits"], s["median_ac_bits"])
        self.assertLess(s["median_ac_bits"], s["max_ac_bits"])
        self.assertAlmostEqual(s["mean_ac_bits"], 58.06, places=2)
        self.assertAlmostEqual(s["median_ac_bits"], 57.95, places=2)
        # Range width 13.4476 bits = 3.97 sigma -- plausible for
        # N=100, and Cloud-9 sits 22.8964 bits (6.75 sigma) above
        # even the ensemble maximum, consistent with 0/100.
        self.assertAlmostEqual(
            s["max_ac_bits"] - s["min_ac_bits"], 13.4476, places=4)
        self.assertAlmostEqual(
            (s["max_ac_bits"] - s["min_ac_bits"]) / s["std_ac_bits"],
            3.966142, places=6)
        self.assertAlmostEqual(self.cloud9 - s["max_ac_bits"],
                               22.8964, places=4)
        self.assertGreater(self.cloud9, s["max_ac_bits"])
        # Bootstrap CI brackets the point z; width 1.7123 sigma.
        lo, hi = s["bootstrap_z_95ci"]
        self.assertLess(lo, s["z_score_vs_cloud9"])
        self.assertLess(s["z_score_vs_cloud9"], hi)
        self.assertAlmostEqual(hi - lo, 1.7123, places=4)
        self.assertIn("[7.91, 9.63]", self.readme)
        # Shapiro p=0.0019 < 0.05: REJECTED label is correct.
        # (p itself unverifiable without the raw ensemble.)
        self.assertLess(s["normality_shapiro_p"], 0.05)
        self.assertIn("REJECTED", s["normality_status"])

    def test_empirical_tail_conventions(self):
        # 0/100 exceedances.  (k+1)/(N+1) = 1/101 = 0.009901,
        # matching README's "approximately 0.0099" and JSON's
        # honest "< 0.01".
        self.assertAlmostEqual(1 / 101, 0.009901, places=6)
        self.assertIn("0.0099", self.readme)
        self.assertIn("0/100", self.readme)
        self.assertEqual(
            self.data["honest_significance"]
            ["against_synthetic_null"]["empirical_p"], "< 0.01")
        # FLAG: but the JSON synthetic_null block stores
        # empirical_p_value exactly 0.0 -- impossible at finite N;
        # the true (k+1)/(N+1) value is 0.009901, and even k/N=0
        # is a resolution statement, not a probability.
        self.assertEqual(self.synth["empirical_p_value"], 0.0)
        self.assertNotAlmostEqual(self.synth["empirical_p_value"],
                                  1 / 101, places=3)

    def test_gaussian_tail_not_claimed(self):
        # If (wrongly) read as Gaussian, z=8.6233 would imply a
        # one-sided p ~ 3.25e-18 -- wildly beyond the N=100
        # empirical resolution (~0.01).  README correctly refuses
        # that conversion; guard the refusal text.
        p = 0.5 * math.erfc(8.6233 / math.sqrt(2.0))
        self.assertAlmostEqual(p / 1e-18, 3.253, places=3)
        self.assertLess(p, 1e-17)
        self.assertIn("should not be converted automatically into "
                      "a Gaussian discovery p-value", self.readme)
        self.assertIn("NOT Gaussian tail prob",
                      self.data["honest_significance"]
                      ["against_synthetic_null"]["z_score"])

    def test_cloud9_uncertainty_not_propagated(self):
        # Cloud-9 carries +-3.2 bits systematic, but z uses the
        # central value only.  At 87.3-3.2=84.1, z falls to 7.68 --
        # still large, but the report never states this sensitivity.
        self.assertEqual(
            self.data["cloud9_measurement"]
            ["systematic_uncertainty_bits"], 3.2)
        z_low = zscore(87.3 - 3.2, self.synth["mean_ac_bits"],
                       self.synth["std_ac_bits"])
        self.assertAlmostEqual(z_low, 7.679408, places=6)
        self.assertLess(z_low, self.synth["bootstrap_z_95ci"][0])

    def test_scenario_table_arithmetic(self):
        # Section 4 scenarios, recomputed: (87.3-mu)/sigma.
        self.assertAlmostEqual(zscore(87.3, 58, 3.4), 8.617647,
                               places=6)   # ~8.62 as stated
        self.assertAlmostEqual(zscore(87.3, 58, 10), 2.93, places=9)
        self.assertIn("~3σ", self.readme)          # 2.93 rounds to ~3
        self.assertAlmostEqual(zscore(87.3, 70, 5), 3.46, places=9)
        self.assertIn("~3–4σ", self.readme)        # 3.46 inside
        self.assertAlmostEqual(zscore(87.3, 85, 3), 0.766667,
                               places=6)   # "much less anomalous"

    # -- TNG radial comparison --------------------------------------------

    def test_tng_individual_values_recompute(self):
        vals = [h["ac_bits"] for h in self.tng["individual_subhalos"]]
        self.assertEqual(vals, [0.0, 0.0548, 0.0156, 0.2648,
                                0.0, 0.0, 0.0156])
        self.assertEqual([h["id"] for h in
                          self.tng["individual_subhalos"]],
                         [32, 36, 37, 38, 41, 42, 43])
        # Median reproduces exactly; README's rounded 0.05/0.09
        # match the recomputed mean/population-std at 2 dp.
        self.assertEqual(statistics.median(vals), 0.0156)
        self.assertEqual(self.tng["median_ac_bits"], 0.0156)
        self.assertAlmostEqual(statistics.fmean(vals), 0.050114,
                               places=6)
        self.assertAlmostEqual(statistics.pstdev(vals), 0.089466,
                               places=6)
        self.assertAlmostEqual(statistics.stdev(vals), 0.096634,
                               places=6)
        self.assertEqual(round(statistics.fmean(vals), 2), 0.05)
        self.assertEqual(round(statistics.pstdev(vals), 2), 0.09)
        # 7 of 20 attempted: 35% yield, as tabled.
        self.assertEqual(self.tng["n_attempted"], 20)
        self.assertEqual(self.tng["n_successful"], 7)
        self.assertAlmostEqual(7 / 20, 0.35, places=9)

    def test_tng_json_mean_std_do_not_reproduce(self):
        # FLAG: JSON mean 0.0529 / std 0.0871 match neither the
        # population (0.0501/0.0895) nor sample (0.0501/0.0966)
        # statistics of its own seven listed values.
        vals = [h["ac_bits"] for h in self.tng["individual_subhalos"]]
        self.assertEqual(self.tng["mean_ac_bits"], 0.0529)
        self.assertEqual(self.tng["std_ac_bits"], 0.0871)
        self.assertGreater(
            abs(self.tng["mean_ac_bits"] - statistics.fmean(vals)),
            0.002)
        self.assertGreater(
            abs(self.tng["std_ac_bits"] - statistics.pstdev(vals)),
            0.002)
        self.assertGreater(
            abs(self.tng["std_ac_bits"] - statistics.stdev(vals)),
            0.009)

    def test_tng_z_does_not_reproduce(self):
        # FLAG: stated z=1011.53 (README 1011.53 / 1011σ).  From
        # JSON's own mean/std: (87.3-0.0529)/0.0871 = 1001.69.
        # From the seven values: 975.23 (population) / 902.89
        # (sample).  None gives 1011.53; it would need std=0.08625
        # at the JSON mean, a number stated nowhere.  (The README
        # rightly calls the comparison invalid anyway -- but the
        # arithmetic is also wrong.)
        self.assertEqual(self.tng["z_score_vs_cloud9"], 1011.53)
        self.assertAlmostEqual(
            zscore(87.3, self.tng["mean_ac_bits"],
                   self.tng["std_ac_bits"]), 1001.688863, places=6)
        vals = [h["ac_bits"] for h in self.tng["individual_subhalos"]]
        self.assertAlmostEqual(
            zscore(87.3, statistics.fmean(vals),
                   statistics.pstdev(vals)), 975.233431, places=6)
        self.assertAlmostEqual(
            zscore(87.3, statistics.fmean(vals),
                   statistics.stdev(vals)), 902.890713, places=6)
        self.assertAlmostEqual((87.3 - 0.0529) / 1011.53, 0.086253,
                               places=6)

    def test_ks_d_reproduces_p_is_rounded_not_zero(self):
        # D=1.0 exactly: synthetic min 50.956 > TNG max 0.2648, so
        # the ECDFs are fully separated.  FLAG: p stored/printed
        # as exactly 0.0 / 0.0000 -- a KS p-value at n=7,m=100 is
        # tiny but strictly positive; 0 is a rounding artefact.
        self.assertGreater(self.synth["min_ac_bits"],
                           max(h["ac_bits"] for h in
                               self.tng["individual_subhalos"]))
        self.assertEqual(
            self.tng["ks_2sample_vs_synthetic"]["D"], 1.0)
        self.assertEqual(
            self.tng["ks_2sample_vs_synthetic"]["p_value"], 0.0)
        self.assertIn("p = 0.0000", self.readme)

    def test_tng_metadata_flags(self):
        self.assertEqual(self.tng["simulation"], "TNG100-1")
        self.assertEqual(self.tng["snapshot"], 99)
        self.assertEqual(self.tng["mass_range_msun"],
                         [1e10, 5e11])
        self.assertAlmostEqual(5e11 / 1e10, 50.0, places=9)
        # FLAG: every individual mass_msun is 0.0 -- placeholder,
        # inconsistent with the stated mass range; no per-halo
        # mass check is possible from this record.
        self.assertTrue(all(h["mass_msun"] == 0.0 for h in
                            self.tng["individual_subhalos"]))
        # API key properly redacted in the record.
        self.assertEqual(self.tng["api_key_prefix"], "REDACTED")
        self.assertEqual(self.tng["api_key_suffix"], "REDACTED")
        self.assertIn("physically invalid", self.tng["caveat"])

    # -- files / reproducibility ------------------------------------------

    def test_named_scripts_absent_from_directory(self):
        # FLAG: README section 5 lists, and section 6 tells the
        # reader to run, two scripts that are NOT in the fetched
        # research/validation/ listing (3 files only).  The
        # reproduce commands cannot work as written from master.
        for script in ("c9_null_ensemble_validation_v2.py",
                       "c9_tng_validation_fixed.py"):
            self.assertIn(script, self.readme)
            self.assertNotIn(script, DIR_LISTING)
        self.assertEqual(len(DIR_LISTING), 3)
        # The synthetic ensemble source is likewise outside this
        # directory and was not fetched: unverified here.
        self.assertIn("research/null-ensemble/"
                      "cloud9_null_ensemble_v3.json", self.readme)

    def test_caveat_file_9597_null(self):
        # Caveat: subHalo pack reports CDM null mean 95.97 bits,
        # z=-1.25 for the same 87.3.  Implied sigma = 8.67/1.25
        # = 6.936 bits -- stated nowhere; ensemble not in repo,
        # by the caveat's own account.  Sign flip vs +8.62 is the
        # whole point and is stated plainly.
        self.assertIn("95.97", self.caveat)
        self.assertIn("−1.25", self.caveat)
        self.assertIn("does not appear anywhere in this repository",
                      self.caveat)
        self.assertAlmostEqual((95.97 - 87.3) / 1.25, 6.936, places=9)
        self.assertAlmostEqual(zscore(87.3, 95.97, 6.936), -1.25,
                               places=9)
        self.assertLess(zscore(87.3, 95.97, 6.936), 0)
        self.assertGreater(self.synth["z_score_vs_cloud9"], 0)
        # Caveat's restatement of the synthetic numbers matches.
        for token in ("58.06", "3.39", "8.62", "0.0019",
                      "[7.91, 9.63]", "1011"):
            self.assertIn(token, self.caveat)

    def test_readme_json_cross_consistency(self):
        # Every headline number appears in both records at the
        # stated precision (except the flagged TNG z/mean/std,
        # which agree with each other but not with the raw values).
        pairs = [("58.06", self.synth["mean_ac_bits"]),
                 ("3.39", self.synth["std_ac_bits"]),
                 ("57.95", self.synth["median_ac_bits"]),
                 ("50.96", self.synth["min_ac_bits"]),
                 ("64.40", self.synth["max_ac_bits"])]
        for token, value in pairs:
            self.assertIn(token, self.readme)
            self.assertEqual(round(value, 2), float(token))
        self.assertIn("87.3 ± 3.2", self.readme)
        self.assertIn("1011.53", self.readme)
        self.assertEqual(self.data["validation_scripts"]
                         ["synthetic_audit"],
                         "research/validation/"
                         "c9_null_ensemble_validation_v2.py")

    # -- toys (invented data, substrate only) ------------------------------

    def test_toy_empirical_exceedance_and_z(self):
        # TOY: invented null of 100 values; substrate for the
        # 0/100 + standardized-distance statements.
        rng = random.Random(20261216)
        null = [rng.gauss(58.0, 3.4) for _ in range(100)]
        k = sum(v >= 87.3 for v in null)
        self.assertEqual(k, 0)
        self.assertAlmostEqual((k + 1) / (100 + 1), 0.009901,
                               places=6)
        z = zscore(87.3, statistics.fmean(null),
                   statistics.pstdev(null))
        self.assertGreater(z, 7.0)  # same order as report, toy only

    def test_toy_ks_statistic(self):
        # TOY: fully separated samples give D=1 (the report's
        # situation); identical samples give D=0; a shifted pair
        # gives the hand-computable 0.5.
        self.assertEqual(ks_statistic([0.0, 0.1, 0.26],
                                      [51.0, 58.0, 64.4]), 1.0)
        self.assertEqual(ks_statistic([1, 2, 3], [1, 2, 3]), 0.0)
        self.assertEqual(ks_statistic([1, 2], [2, 3]), 0.5)

    def test_toy_bootstrap_mean_ci(self):
        # TOY: seeded bootstrap of a mean -- substrate for the
        # report's bootstrap CI on z (whose raw ensemble is
        # unavailable here).  Deterministic under the seed.
        rng = random.Random(42)
        sample = [rng.gauss(58.0, 3.4) for _ in range(100)]
        means = sorted(
            statistics.fmean(rng.choice(sample) for _ in range(100))
            for _ in range(2000))
        lo, hi = means[50], means[1949]  # ~2.5th / 97.5th pct
        self.assertLess(lo, statistics.fmean(sample))
        self.assertLess(statistics.fmean(sample), hi)
        # CI half-width ~1.96*3.4/sqrt(100) = 0.67 bits.
        self.assertAlmostEqual((hi - lo) / 2, 0.67, delta=0.25)


if __name__ == "__main__":
    unittest.main()
