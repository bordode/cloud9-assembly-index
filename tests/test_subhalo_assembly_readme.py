"""Worked experiment for subhalo_assembly/README.md.

What this computes
------------------
Checks the claims in the Cloud 9 Assembly README (dark-matter
subhalo pipeline, variational models) against the only other file
actually in subhalo_assembly/ on master as fetched 2026-12-16:
subhalo_config.json (646 bytes; README 1863 bytes).  The directory
held exactly those two files -- no code.  Files are read
repo-layout first (../subhalo_assembly/ relative to this test file,
i.e. tests/ at the repo root), then the sandbox mirror
../repo-layout/subhalo_assembly/, then the fetched copies under
../sources/subhalo_assembly/.

Checked: config schema/types and README<->config consistency, the
pickup-date weekday, the sanitized/no-credentials claim by pattern
scan, and -- plainly labelled as toys with invented inputs -- the
substrate arithmetic the stated feature set implies (circular-
velocity and virial mass estimators, identity-predictor leakage,
threshold tail probabilities, raw-feature scale dominance).
No repo code is run (there is none in the directory); no network.

What this does NOT show
-----------------------
Anything about dark matter, IllustrisTNG, or variational models.
No pipeline, notebook, requirements file, or backend exists in
this directory to run, and no subhalo data ships beside the
README, so no anomaly score, mass estimate, or execution mode
can be reproduced -- only the internal consistency of the two
text files and the arithmetic their feature names imply.
Whether requirements.txt / src/ exist elsewhere in the repo
(e.g. at the root) was not fetched and is unverified here; the
README's own tree places them inside this package, where the
fetched listing shows they are absent.

Flags found (asserted at their true values below, not fudged):
  * The README's Repository Structure tree lists requirements.txt,
    config.py, notebooks/Cloud9_Assembly_Main_Notebook.ipynb and
    src/{circuits,backend,analysis}/ -- none of them is in the
    fetched directory (2 files only).  Both setup commands
    (`pip install -r requirements.txt`,
    `python -m src.analysis.anomaly_detector`) therefore cannot
    work from this package as written.
  * The tree root is `cloud9-assembly/`; the actual directory is
    `subhalo_assembly/` inside cloud9-assembly-index.
  * "high-dimensional features" vs a config feature list of 4.
  * Target leakage risk, undefined: input feature `mass` vs
    target `total_subhalo_mass`, with no definition separating
    them; the other three features also determine a mass scale
    physically (see the estimator toys).
  * Evaluation metric `XDM_score`, threshold 0.05: defined
    nowhere -- not mentioned in the README at all; no units,
    direction (above/below = anomalous), or calibration.
  * No units, redshift, sample size, or feature scaling stated
    anywhere; snapshot 99 stands alone.
  * Pickup date Saturday 2026-11-07 is calendrically correct but
    was already 39 days past when fetched (2026-12-16), while
    the README still speaks of it in the future tense.
  * Rendering: UTF-8 BOM, no markdown headings or code fences;
    private-use glyphs U+EC02/U+EC03 stand where fences/headings
    presumably were, so the file does not render as structured
    markdown.
"""

import datetime
import json
import math
import re
import statistics
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("subhalo_assembly")
_CANDIDATES = [
    _HERE.parent / _REL,                        # repo layout
    _HERE.parent / "repo-layout" / _REL,        # sandbox mirror
    _HERE.parent / "sources" / "subhalo_assembly",  # fetched copies
]

# Directory listing of subhalo_assembly/ fetched 2026-12-16
# (name -> size in bytes).  Exactly two files, neither of them code.
DIR_LISTING = {"README.md": 1863, "subhalo_config.json": 646}
FETCHED = datetime.date(2026, 12, 16)

# Physical constants (SI / IAU nominal), for the estimator toys.
G = 6.67430e-11            # m^3 kg^-1 s^-2
MSUN = 1.98847e30          # kg
KPC = 3.0856775814913673e19  # m


def load(name):
    for root in _CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


def resolved_root():
    for root in _CANDIDATES:
        if (root / "README.md").is_file():
            return root
    raise FileNotFoundError("subhalo_assembly")


def all_keys(obj):
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(k)
            keys |= all_keys(v)
    elif isinstance(obj, list):
        for v in obj:
            keys |= all_keys(v)
    return keys


class TestSubhaloAssemblyReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load("README.md")
        cls.config_text = load("subhalo_config.json")
        cls.config = json.loads(cls.config_text)
        cls.spec = cls.config["data_specification"]
        cls.modes = cls.config["execution_modes"]

    # -- directory / structure ------------------------------------------

    def test_directory_holds_exactly_two_noncode_files(self):
        # Audit said no code in the directory; the fetched listing
        # confirms it: README + one JSON config, nothing else.
        self.assertEqual(set(DIR_LISTING),
                         {"README.md", "subhalo_config.json"})
        for name in DIR_LISTING:
            self.assertNotRegex(name, r"\.(py|ipynb|txt|sh)$")
        # The staged copies match the fetched sizes byte for byte.
        root = resolved_root()
        for name, size in DIR_LISTING.items():
            self.assertEqual((root / name).stat().st_size, size)

    def test_tree_claimed_paths_absent_from_directory(self):
        # FLAG: the Repository Structure tree promises five things
        # the fetched directory does not contain.  Asserted absent
        # (true value), not silently assumed present.
        claimed = ["requirements.txt", "config.py",
                   "Cloud9_Assembly_Main_Notebook.ipynb",
                   "notebooks/", "src/", "circuits/", "backend/",
                   "analysis/"]
        for name in claimed:
            self.assertIn(name, self.readme)       # README claims it
            self.assertNotIn(name.rstrip("/"), DIR_LISTING)
            self.assertFalse((resolved_root() / name).exists(), name)

    def test_setup_commands_cannot_run_from_this_package(self):
        # FLAG: both commands name prerequisites absent above.
        # `python -m src.analysis.anomaly_detector` additionally
        # implies src/analysis/anomaly_detector.py, a file the
        # tree never even lists (only the analysis/ directory).
        self.assertIn("pip install -r requirements.txt", self.readme)
        self.assertIn("python -m src.analysis.anomaly_detector",
                      self.readme)
        self.assertNotIn("anomaly_detector.py", self.readme)
        self.assertIn("Execute via Jupyter Notebook or CLI",
                      self.readme)  # notebook likewise absent

    def test_tree_root_name_mismatch(self):
        # FLAG: tree root `cloud9-assembly/` is neither this
        # directory (`subhalo_assembly/`) nor the repo
        # (cloud9-assembly-index).  The project name itself is
        # consistent between README title and config.
        self.assertIn("cloud9-assembly/", self.readme)
        self.assertNotIn("subhalo_assembly/", self.readme)
        self.assertEqual(self.config["project"], "Cloud 9 Assembly")
        self.assertIn("Cloud 9 Assembly", self.readme)

    # -- config schema ----------------------------------------------------

    def test_config_top_level_schema(self):
        self.assertEqual(
            set(self.config),
            {"project", "version", "target_agent",
             "scheduled_pickup", "publication_status",
             "hardware_anonymized", "data_specification",
             "execution_modes"})
        self.assertIs(self.config["hardware_anonymized"], True)
        self.assertEqual(self.config["target_agent"], "subhalo.AI")
        self.assertEqual(self.config["publication_status"],
                         "Sanitized - Public Ready")
        # Version parses as semver 1.0.0 -- for a package with no
        # code in the directory (see listing test).
        parts = self.config["version"].split(".")
        self.assertEqual([int(p) for p in parts], [1, 0, 0])

    def test_data_specification_schema(self):
        self.assertEqual(
            set(self.spec),
            {"simulation_source", "snapshot", "input_features",
             "target", "evaluation"})
        self.assertEqual(self.spec["simulation_source"], "TNG100-1")
        self.assertIn("TNG100-1", self.readme)
        self.assertEqual(self.spec["snapshot"], 99)
        self.assertIsInstance(self.spec["snapshot"], int)
        self.assertNotIsInstance(self.spec["snapshot"], bool)
        self.assertEqual(self.spec["target"], "total_subhalo_mass")
        self.assertEqual(set(self.spec["evaluation"]),
                         {"anomaly_metric", "threshold"})

    def test_feature_list_exactly_four(self):
        feats = self.spec["input_features"]
        self.assertEqual(feats, ["mass", "velocity_dispersion",
                                 "radius", "circular_velocity"])
        self.assertEqual(len(feats), len(set(feats)))  # unique
        # FLAG: README sells "high-dimensional features"; the
        # config supplies 4.  Four is not high-dimensional by any
        # usual usage, and no embedding/expansion is described.
        self.assertIn("high-dimensional features", self.readme)
        self.assertEqual(len(feats), 4)
        self.assertNotIn(self.spec["target"], feats)

    def test_no_units_redshift_sample_or_scaling_stated(self):
        # FLAG: nothing states feature units (Msun? kpc? km/s?),
        # the redshift of snapshot 99, how many subhalos, or any
        # normalisation -- all needed to reproduce a pipeline.
        for token in ("kpc", "km/s", "Msun", "redshift", "z =",
                      "normalis", "normaliz", "standardis",
                      "standardiz"):
            self.assertNotIn(token, self.readme)
            self.assertNotIn(token, self.config_text)
        keys = all_keys(self.config)
        for key in ("units", "redshift", "n_subhalos", "scaler",
                    "normalization", "seed", "model"):
            self.assertNotIn(key, keys)

    # -- leakage / physics substrate (toys) -------------------------------

    def test_mass_feature_vs_mass_target_leakage_undefined(self):
        # FLAG: input `mass` vs target `total_subhalo_mass` are
        # never distinguished (e.g. stellar vs total, aperture vs
        # virial).  TOY: if they are the same quantity, the
        # identity predictor is perfect and the "variational
        # model" has nothing to learn.
        self.assertIn("mass", self.spec["input_features"])
        self.assertIn("mass", self.spec["target"])
        self.assertNotIn("stellar", self.readme)
        self.assertNotIn("stellar", self.config_text)
        y = [1.0e11, 5.0e11, 1.0e12, 3.0e12]  # invented targets
        pred = list(y)                        # identity on `mass`
        ss_res = sum((a - b) ** 2 for a, b in zip(y, pred))
        ss_tot = sum((v - statistics.fmean(y)) ** 2 for v in y)
        self.assertEqual(1.0 - ss_res / ss_tot, 1.0)  # R^2 = 1

    def test_toy_circular_velocity_mass_estimator(self):
        # TOY substrate: M(<r) = V_circ^2 r / G.  Invented inputs
        # V=200 km/s, r=100 kpc give 9.30e11 Msun; inverting, a
        # 1e12 Msun halo at 100 kpc has V_circ = 207.4 km/s.
        # So `circular_velocity` + `radius` alone fix the target's
        # scale -- the features are not independent of the target.
        m = (200e3) ** 2 * (100 * KPC) / G / MSUN
        self.assertAlmostEqual(m / 1e11, 9.30006, places=5)
        v = math.sqrt(G * 1e12 * MSUN / (100 * KPC)) / 1e3
        self.assertAlmostEqual(v, 207.3897, places=4)
        # Scaling: M doubles with r, quadruples with V.
        m2 = (400e3) ** 2 * (200 * KPC) / G / MSUN
        self.assertAlmostEqual(m2 / m, 8.0, places=9)

    def test_toy_virial_dispersion_mass_estimator(self):
        # TOY substrate: M ~ 3 sigma^2 r / G (isotropic virial
        # order of magnitude).  sigma=150 km/s, r=100 kpc gives
        # 1.569e12 Msun -- same order as the V_circ estimator
        # above, i.e. `velocity_dispersion` is a third route to
        # the target scale.  Which estimator (if any) the absent
        # "subhalo mass estimators" use is unstated.
        m = 3 * (150e3) ** 2 * (100 * KPC) / G / MSUN
        self.assertAlmostEqual(m / 1e12, 1.569385, places=6)
        self.assertIn("subhalo mass estimators", self.readme)

    def test_toy_raw_feature_scale_dominance(self):
        # TOY: unscaled features span ~10 orders of magnitude
        # (mass ~1e12 vs radius ~100 in the units guessed above),
        # so any distance/loss on raw values is mass-dominated.
        # No scaling is configured (see units test), so a
        # variational model on raw inputs would need it added.
        mass, radius = 1.0e12, 100.0
        self.assertAlmostEqual(math.log10(mass / radius), 10.0,
                               places=9)
        # The mass term outweighs the radius term by 1e20, so the
        # mass share of squared distance rounds to exactly 1.0.
        self.assertAlmostEqual(
            ((0.01 * mass) / (0.01 * radius)) ** 2, 1e20, delta=1e5)
        dist_sq = (0.01 * mass) ** 2 + (0.01 * radius) ** 2
        self.assertEqual((0.01 * mass) ** 2 / dist_sq, 1.0)

    # -- evaluation metric --------------------------------------------------

    def test_xdm_score_undefined_threshold_005(self):
        # FLAG: XDM_score appears only in the config; the README
        # never mentions it, and neither file defines it, its
        # units, or which side of 0.05 is anomalous.
        ev = self.spec["evaluation"]
        self.assertEqual(ev["anomaly_metric"], "XDM_score")
        self.assertEqual(ev["threshold"], 0.05)
        self.assertNotIn("XDM", self.readme)
        self.assertEqual(self.config_text.count("XDM_score"), 1)
        self.assertGreater(ev["threshold"], 0.0)
        self.assertLess(ev["threshold"], 1.0)
        self.assertAlmostEqual(ev["threshold"] * 100, 5.0, places=9)

    def test_toy_threshold_tail_ambiguity(self):
        # TOY: IF 0.05 were a tail probability, it means z=1.645
        # one-sided or z=1.960 two-sided -- a materially different
        # cut, and ~5 false flags per 100 background subhalos.
        # The files do not say it is a probability at all.
        nd = statistics.NormalDist()
        self.assertAlmostEqual(nd.inv_cdf(0.95), 1.644854, places=6)
        self.assertAlmostEqual(nd.inv_cdf(0.975), 1.959964, places=6)
        self.assertAlmostEqual(100 * 0.05, 5.0, places=9)
        # Deterministic constructed background: exactly the top
        # 5 of 100 uniform scores cross a 0.95 quantile cut.
        scores = [i / 100 for i in range(100)]
        self.assertEqual(sum(s > 0.95 for s in scores), 4)
        self.assertEqual(sum(s >= 0.95 for s in scores), 5)

    # -- execution modes ------------------------------------------------------

    def test_execution_modes_readme_config_consistency(self):
        # The one clean cross-check: dual paths in prose map onto
        # the two config strings, defaulting to local.
        self.assertEqual(set(self.modes),
                         {"default", "remote", "fallback_enabled"})
        self.assertEqual(self.modes["default"], "local_simulator")
        self.assertEqual(self.modes["remote"],
                         "managed_cloud_backend")
        self.assertIs(self.modes["fallback_enabled"], True)
        self.assertIn("dual execution paths", self.readme)
        self.assertIn("Local Simulation Mode: CPU/GPU simulator",
                      self.readme)
        self.assertIn("Remote Cloud Mode: Scalable managed cloud",
                      self.readme)
        # FLAG: "fallback" occurs once, as a tree comment on the
        # absent backend/ directory; no fallback behaviour (when,
        # to what, logged how) is specified anywhere.
        self.assertEqual(self.readme.lower().count("fallback"), 1)

    def test_env_var_toggle_unnamed(self):
        # FLAG: "standard environment variables" are invoked but
        # no variable is named in either file (no UPPER_SNAKE
        # token anywhere), so the toggle cannot be operated.
        self.assertIn("standard environment variables", self.readme)
        for text in (self.readme, self.config_text):
            self.assertEqual(
                re.findall(r"[A-Z][A-Z0-9]+_[A-Z0-9_]+", text), [])

    def test_variational_claim_has_no_model_specification(self):
        # FLAG: "variational models" (x2, once "ansatz builders" --
        # quantum-circuit vocabulary) but no model, ansatz, qubit,
        # layer, optimiser, or loss is specified in either file,
        # and src/circuits/ is absent.  Unverifiable as stated.
        self.assertEqual(self.readme.lower().count("variational"), 2)
        self.assertIn("ansatz", self.readme)
        for token in ("qubit", "optimis", "optimiz", "loss",
                      "epochs", "learning rate"):
            self.assertNotIn(token, self.readme.lower())
        self.assertNotIn("model", all_keys(self.config))

    # -- pickup date / sanitization ------------------------------------------

    def test_pickup_date_weekday_correct_but_past(self):
        # Saturday 2026-11-07 is calendrically right in both
        # files -- and was 39 days before the 2026-12-16 fetch,
        # while the README still says "prepped for automated
        # pick-up ... on" that date (stale future tense; whether
        # pick-up happened is recorded nowhere here).
        pickup = datetime.date(2026, 11, 7)
        self.assertEqual(pickup.strftime("%A"), "Saturday")
        self.assertIn("Saturday, November 7, 2026", self.readme)
        self.assertEqual(self.config["scheduled_pickup"],
                         "2026-11-07 (Saturday)")
        self.assertEqual((FETCHED - pickup).days, 39)
        self.assertIn("prepped for automated pick-up", self.readme)

    def test_sanitized_claim_no_credential_patterns(self):
        # The sanitization claim holds for these two files: no
        # key/token/password/secret assignments, no provider or
        # account identifiers, hardware_anonymized true.  (The
        # word "credentials" itself appears, in the claim.)
        self.assertIn("strictly sanitized", self.readme)
        self.assertIn("credentials", self.readme)
        blob = self.readme + self.config_text
        for pattern in (r"api[_-]?key\s*[:=]", r"password\s*[:=]",
                        r"secret\s*[:=]", r"token\s*[:=]",
                        r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]+",
                        r"-----BEGIN"):
            self.assertIsNone(re.search(pattern, blob, re.I), pattern)
        self.assertIs(self.config["hardware_anonymized"], True)

    def test_readme_config_cross_mentions(self):
        # subhalo.AI and the config filename are each named three
        # times in the README, matching the config's target_agent.
        self.assertEqual(self.readme.count("subhalo.AI"), 3)
        self.assertEqual(self.readme.count("subhalo_config.json"), 3)
        self.assertIn("dark matter subhalo", self.readme)
        self.assertIn("anomaly detection", self.readme)

    # -- rendering -------------------------------------------------------------

    def test_markdown_rendering_broken(self):
        # FLAG: UTF-8 BOM, zero markdown headings, zero code
        # fences; private-use U+EC03/U+EC02 (3 each) stand where
        # the tree/command blocks begin and end.  As shipped this
        # renders as flat paragraphs with stray glyphs.
        self.assertTrue(self.readme.startswith("\ufeff"))
        lines = self.readme.splitlines()
        self.assertFalse(any(l.startswith("#") for l in lines))
        self.assertNotIn("```", self.readme)
        self.assertEqual(self.readme.count("\uec03"), 3)
        self.assertEqual(self.readme.count("\uec02"), 3)
        # Headings exist only as bare lines -- two of them glued
        # to a private-use glyph with no intervening newline.
        for heading in ("Overview", "Repository Structure"):
            self.assertIn("\n" + heading + "\n", self.readme)
        for heading in ("Setup & Execution",
                        "Integration with subhalo.AI"):
            self.assertIn("\uec02" + heading + "\n", self.readme)
        # Neither file ends with a newline.
        self.assertFalse(self.readme.endswith("\n"))
        self.assertFalse(self.config_text.endswith("\n"))


if __name__ == "__main__":
    unittest.main()
