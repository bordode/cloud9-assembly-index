"""Worked experiment for research/README_SIMULATION_SUITE.md.

What this computes
------------------
The README describes a Monte Carlo anthropic-selection suite: 7
experiments at N=20,000 planetary systems each, a yield and an
F/G/K/M observer split per experiment, a flare_denom phase
transition at fd ~= 2.5 (Exp 6 sweep), and a nearest-star
habitability ranking (12 systems < 12 ly; Tau Ceti 0.716, Alpha
Centauri B 0.676, Ross 128 0.583).

FLAG (files): the two scripts the README names, ``cloud9_colab.py``
and ``final.py``, do not exist on master at the repo root or under
research/ (checked 2026-12-16), and its Colab quick-start wget URL
points at branch ``main`` / repo root.  The only suite script in
the repo is ``research/cloud9_colab_v150_complete_suite.py``
(v1.5.0, matching the README's version), fetched to
../sources/simulation-suite/.  This test reimplements that script's
core exactly -- same presets, seed rule (42 + exp*7919), IMF
weights [0.15, 0.20, 0.65], age/base uniform ranges, lognormal
metallicity, tanh flare penalty, sigmoid, Phi filter, UV-decay
flare_denom, sweep and nearest-star scoring, including the RNG
draw order (numpy is required to reproduce the seeded draws; the
repo code itself is not run, and no network/TNG call is made, so
Exp 5 is the script's analytic fallback).  All experiments are run
at the full N=20,000 with the script's own seeds, so the asserted
values are exact for this code, not tolerance-based estimates.

What this does NOT show
-----------------------
Anything about real stellar habitability or observer demographics:
every input distribution and threshold is a hardcoded modelling
choice (contrary to the README's "No hardcoded parameters"), ages
run to 20 Gyr (K) and 100 Gyr (M), metallicity is drawn
independently of stellar type, and there is no bootstrap null
distribution in the code despite the README claiming one is
"computed per-run".  More importantly, the README's results table
does NOT reproduce from the only suite script in the repo: every
experiment's yield and type split differs materially (asserted
below at their true values, each flagged), Exp 4's claimed 33.4%
M-dwarf share is impossible under the code (M-dwarf Phi is drawn
from U[0.05, 0.50] against a 0.55 threshold, so exactly 0% can
pass), Exp 1/2 yields of 65%/97% are unreachable when
hab = base * clip(0.5*z) * penalty must exceed 0.5/0.3, and the
sweep's M-dwarf crossover sits near fd ~= 3.2-3.8, not 2.5.  The
nearest-star scores do reproduce exactly.  The footer claims
(SDSS +2.462 sigma, IBM Kingston 98.1% Bell fidelity) appear
nowhere in the suite code and are not tested here.
"""

import json
import math
import re
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_SRC_DIR = _HERE.parent / "sources" / "simulation-suite"
_SCRIPT = _SRC_DIR / "cloud9_colab_v150_complete_suite.py"
_KDWARF_JSON = _SRC_DIR / "C9-2026-ASTROBIO-006-KDWARF.json"

# README table: exp -> (yield %, F/G %, K %, M %)
README_TABLE = {
    0: (2.52, 58.2, 41.6, 0.2),
    1: (65.25, 7.1, 17.3, 75.6),
    2: (97.39, 4.9, 13.3, 81.8),
    3: (20.27, 17.2, 33.3, 49.4),
    4: (14.44, 23.3, 43.3, 33.4),
    5: (8.96, 39.4, 60.6, 0.0),
    7: (5.13, 26.7, 55.3, 18.0),
}

# True values from the reimplementation below at N=20,000, seed
# 42 + exp*7919 (yield = observers; for Exp 4 the type split is
# over conscious systems, as in the script's analyze()).
TRUE_TABLE = {
    0: (4.15, 71.6, 28.4, 0.0),
    1: (9.64, 31.0, 11.9, 57.1),
    2: (42.37, 25.0, 18.7, 56.3),
    3: (3.48, 35.5, 9.9, 54.6),
    4: (9.38, 58.7, 41.3, 0.0),   # conscious yield is 2.50%
    5: (9.54, 29.7, 11.4, 59.0),  # analytic fallback, no TNG key
    7: (9.33, 31.6, 12.0, 56.5),
}

PRESETS = [
    {"exp": 0, "flare_denom": 1.0, "m_penalty": 0.3,
     "pg_base": 0.5, "hab_threshold": 0.5},
    {"exp": 1, "flare_denom": 5.0, "pg_base": 0.5, "hab_threshold": 0.5},
    {"exp": 2, "flare_denom": 20.0, "pg_base": 0.5, "hab_threshold": 0.3},
    {"exp": 3, "flare_denom": 5.0, "sigmoid_k": 10.0,
     "sigmoid_mid": 0.45, "pg_base": 0.5, "hab_threshold": 0.5},
    {"exp": 4, "flare_denom": 5.0, "phi_threshold": 0.55,
     "pg_base": 0.5, "hab_threshold": 0.5},
    {"exp": 5, "flare_denom": 5.0, "pg_base": 0.5, "hab_threshold": 0.5},
    {"exp": 7, "use_uv_decay": True, "atm_depth": 1.0,
     "pg_base": 0.5, "hab_threshold": 0.5},
]


def uv_flare_denom(star_types, ages):
    """Script's uv_flare_denom_vec (atm_depth_bar=1)."""
    result = np.full(len(star_types), 12.0)
    result[star_types == "K"] = 8.0
    is_m = star_types == "M"
    t_c = np.maximum(ages[is_m], 1.0)
    result[is_m] = np.clip(2.0 / (t_c ** -0.5), 0.5, 50.0)
    return result


def _draw_ages(star_types, rng):
    ages = np.zeros(len(star_types))
    for t, lo, hi in (("F/G", 1.0, 10.0), ("K", 2.0, 20.0),
                      ("M", 1.0, 100.0)):
        mask = star_types == t
        ages[mask] = rng.uniform(lo, hi, int(mask.sum()))
    return ages


def compute_habitability(star_types, p_planet, ages, cfg, rng):
    base = np.zeros(len(star_types))
    for t, lo, hi in (("F/G", 0.50, 1.00), ("K", 0.30, 0.80),
                      ("M", 0.05, 0.95)):
        mask = star_types == t
        base[mask] = rng.uniform(lo, hi, int(mask.sum()))
    if cfg.get("use_uv_decay", False):
        fd_vec = uv_flare_denom(star_types, ages)
    else:
        fd_vec = np.full(len(star_types),
                         float(cfg.get("flare_denom", 1.0)))
    flare_pen = np.ones(len(star_types))
    is_m = star_types == "M"
    flare_pen[is_m] = (np.tanh((fd_vec[is_m] - 2.0) / 1.2) * 0.5
                       + 0.5) * cfg.get("m_penalty", 1.0)
    hab = base * p_planet * flare_pen
    if cfg.get("sigmoid_k") is not None:
        mid = cfg.get("sigmoid_mid", 0.4)
        hab = hab * (1.0 / (1.0 + np.exp(-cfg["sigmoid_k"]
                                         * (hab - mid))))
    return hab


def simulate(cfg):
    """Script's simulate(), analytic metallicity fallback only."""
    rng = np.random.default_rng(cfg["seed"] + cfg.get("exp", 0) * 7919)
    n = cfg["N"]
    star_types = rng.choice(["F/G", "K", "M"], size=n,
                            p=[0.15, 0.20, 0.65])
    ages = _draw_ages(star_types, rng)
    z_sample = np.clip(rng.lognormal(0.0, 0.3, n), 0.05, 5.0)
    p_planet = np.clip(cfg.get("pg_base", 0.5) * z_sample, 0.05, 1.0)
    hab = compute_habitability(star_types, p_planet, ages, cfg, rng)
    observers = hab > cfg.get("hab_threshold", 0.5)
    if cfg.get("phi_threshold") is not None:
        # np.where evaluates all three uniforms, as in the script.
        phi = np.where(star_types == "K", rng.uniform(0.6, 1.0, n),
              np.where(star_types == "F/G", rng.uniform(0.3, 0.8, n),
                       rng.uniform(0.05, 0.5, n)))
        conscious = observers & (phi > cfg["phi_threshold"])
    else:
        conscious = observers
    return star_types, ages, observers, conscious


def run_preset(preset, n=20000):
    cfg = {"N": n, "seed": 42, **preset}
    star_types, ages, observers, conscious = simulate(cfg)
    active = conscious if "phi_threshold" in preset else observers
    shares = tuple(100.0 * float((star_types[active] == t).mean())
                   for t in ("F/G", "K", "M"))
    return {
        "yield_pct": 100.0 * float(observers.mean()),
        "conscious_pct": 100.0 * float(conscious.mean()),
        "shares": shares,
        "mean_age": float(ages[active].mean()),
        "n_active": int(active.sum()),
    }


class TestReadmeTableArithmetic(unittest.TestCase):
    def test_type_shares_sum_to_100_and_yields_are_counts(self):
        for exp, (yield_pct, fg, k, m) in README_TABLE.items():
            with self.subTest(exp=exp):
                self.assertAlmostEqual(fg + k + m, 100.0, delta=0.15)
                # A yield at N=20,000 must be a whole count / 200.
                self.assertAlmostEqual(yield_pct * 200,
                                       round(yield_pct * 200),
                                       places=6)

    def test_experiment_count_is_eight_not_seven(self):
        # FLAG: README says "Runs 7 experiments" but its table has
        # 8 rows (0-7); the script has 7 presets plus the Exp 6
        # sweep = 8 experiment runs.
        self.assertEqual(sorted(README_TABLE), [0, 1, 2, 3, 4, 5, 7])
        self.assertEqual(len(PRESETS), 7)  # + sweep Exp 6 = 8


class TestExperimentsDoNotReproduce(unittest.TestCase):
    """Full N=20,000, script seeds: exact values, README flagged."""

    @classmethod
    def setUpClass(cls):
        cls.results = {p["exp"]: run_preset(p) for p in PRESETS}

    def test_true_yields_and_shares(self):
        for exp, (yield_pct, fg, k, m) in TRUE_TABLE.items():
            with self.subTest(exp=exp):
                r = self.results[exp]
                self.assertAlmostEqual(r["yield_pct"], yield_pct,
                                       delta=0.01)
                for got, want in zip(r["shares"], (fg, k, m)):
                    self.assertAlmostEqual(got, want, delta=0.1)

    def test_every_readme_row_differs_materially(self):
        # FLAG: no row of the README table reproduces from the
        # v1.5.0 script in the repo -- yields are off by 0.6 to
        # 55.0 percentage points, every type split is off by
        # >10 points somewhere, and the claimed K-dwarf dominance
        # in Exps 4/5/7 (K = 43.3/60.6/55.3%) becomes K = 41.3%
        # of a much smaller conscious set, 11.4% and 12.0%.
        for exp, readme in README_TABLE.items():
            with self.subTest(exp=exp):
                r = self.results[exp]
                self.assertGreater(
                    abs(r["yield_pct"] - readme[0]), 0.5)
                self.assertGreater(
                    max(abs(got - want) for got, want
                        in zip(r["shares"], readme[1:])), 10.0)

    def test_exp4_m_dwarf_share_is_exactly_zero_by_construction(self):
        # FLAG: M-dwarf Phi ~ U[0.05, 0.50] can never exceed the
        # 0.55 threshold, so README's 33.4% M share (and any
        # "K dwarfs lead" reading that includes M) is impossible
        # under this code; conscious yield is 2.50%, not 14.44%
        # (which matches neither observers 9.38% nor conscious).
        r = self.results[4]
        self.assertEqual(r["shares"][2], 0.0)
        self.assertAlmostEqual(r["conscious_pct"], 2.50, delta=0.01)
        self.assertLess(0.50, 0.55)  # max M Phi < threshold

    def test_exp5_fallback_is_exp1_with_a_different_seed(self):
        # FLAG: without a TNG key (README: "TNG data is optional
        # (skips if unavailable)") Exp 5 has Exp 1's exact config;
        # only the seed offset differs.  Metallicity is drawn
        # independently of stellar type, so even with real TNG z
        # the code has no type-selective metallicity filter that
        # could produce README's K=60.6%, M=0.0%.  Fallback truth:
        # yield 9.54%, M still the majority at 59.0%.
        r1, r5 = self.results[1], self.results[5]
        self.assertAlmostEqual(r5["yield_pct"], r1["yield_pct"],
                               delta=0.5)
        self.assertGreater(r5["shares"][2], 50.0)
        self.assertLess(r5["shares"][1], 20.0)

    def test_exp7_uv_decay_still_m_dwarf_majority(self):
        # FLAG: M ages U[1,100] Gyr make fd = 2*sqrt(age) large
        # for most M dwarfs, so the flare penalty saturates near
        # 1 and Exp 7 resembles Exp 1 (M=56.5%), not README's
        # K=55.3% / M=18.0% "K via stellar age".
        self.assertGreater(self.results[7]["shares"][2], 50.0)
        self.assertLess(self.results[7]["shares"][1], 20.0)

    def test_qualitative_orderings_that_do_hold(self):
        # What survives: relaxing the M penalty (Exp 0 -> 1) does
        # flood observers with M dwarfs, and Exp 0 is F/G-led.
        self.assertGreater(self.results[0]["shares"][0], 50.0)
        self.assertGreater(self.results[1]["shares"][2],
                           self.results[0]["shares"][2] + 50.0)
        self.assertGreater(self.results[2]["yield_pct"],
                           self.results[1]["yield_pct"])


class TestFlareDenomSweep(unittest.TestCase):
    def _shares_at(self, fd):
        cfg = {"N": 20000, "seed": 42, "exp": 6,
               "flare_denom": float(fd), "pg_base": 0.5,
               "hab_threshold": 0.5}
        star_types, _, observers, _ = simulate(cfg)
        return tuple(100.0 * float((star_types[observers] == t).mean())
                     for t in ("F/G", "K", "M"))

    def test_tanh_penalty_values(self):
        # Penalty midpoint is fd=2.0 (pen=0.5), not 2.5 (pen=0.697);
        # it is already 0.993 at fd=5, so the "transition" is the
        # smooth tanh the code hardcodes, saturating by fd ~ 7.
        for fd, want in ((1.0, 0.159), (2.0, 0.500), (2.5, 0.697),
                         (5.0, 0.993)):
            pen = math.tanh((fd - 2.0) / 1.2) * 0.5 + 0.5
            self.assertAlmostEqual(pen, want, delta=0.001)

    def test_crossover_is_near_3_point_5_not_2_point_5(self):
        # FLAG: at the README's critical fd ~= 2.5, M dwarfs are
        # still a small minority (~19% at fd=2.61, the nearest
        # sweep grid point); M overtakes F/G only between the
        # grid points 3.16 (M=41.1% < F/G=43.7%) and 3.83
        # (M=51.3%), and shares saturate by fd ~= 6.8.  The sweep
        # also reseeds identically at every fd (exp=6), so it is
        # one fixed population re-thresholded, not 25 independent
        # Monte Carlo runs.
        fg, k, m = self._shares_at(2.610)
        self.assertAlmostEqual(m, 18.6, delta=0.1)
        self.assertGreater(fg, m + 30.0)
        fg_lo, _, m_lo = self._shares_at(3.162)
        fg_hi, _, m_hi = self._shares_at(3.831)
        self.assertLess(m_lo, fg_lo)
        self.assertGreater(m_hi, fg_hi)
        self.assertGreater(m_hi, 50.0)
        _, _, m_sat = self._shares_at(100.0)
        self.assertAlmostEqual(m_sat, 56.6, delta=0.1)

    def test_uv_flare_denom_law(self):
        types = np.array(["F/G", "K", "M", "M", "M", "M"])
        ages = np.array([5.0, 5.0, 1.0, 4.0, 25.0, 100.0])
        # M: fd = 2*sqrt(age); K fixed 8, F/G fixed 12.
        np.testing.assert_allclose(
            uv_flare_denom(types, ages),
            [12.0, 8.0, 2.0, 4.0, 10.0, 20.0])


# (name, dist_ly, type, age_gyr, has_known_planet) as in the script
NEAREST_STARS = [
    ("Proxima Centauri", 4.24, "M", 4.85, True),
    ("Alpha Centauri A", 4.37, "F/G", 6.5, False),
    ("Alpha Centauri B", 4.37, "K", 6.5, False),
    ("Barnard's Star", 5.96, "M", 10.0, False),
    ("Wolf 359", 7.79, "M", 1.0, False),
    ("Lalande 21185", 8.29, "M", 7.5, False),
    ("Sirius A", 8.60, "F/G", 0.24, False),
    ("Epsilon Eridani", 10.50, "K", 0.8, True),
    ("Lacaille 9352", 10.68, "M", 6.0, False),
    ("Ross 128", 11.03, "M", 9.0, True),
    ("Tau Ceti", 11.91, "F/G", 5.8, True),
    ("Epsilon Indi A", 11.83, "K", 3.7, False),
]


def score_star(star):
    name, _, stype, age, has_planet = star
    type_base = {"F/G": 0.78, "K": 0.82, "M": 0.55}[stype]
    if age < 1.0:
        age_f = 0.25
    elif age < 3.0:
        age_f = 0.25 + 0.40 * (age - 1.0) / 2.0
    elif age <= 8.0:
        age_f = 0.65 + 0.25 * (age - 3.0) / 5.0
    else:
        age_f = max(0.50, 0.90 - 0.02 * (age - 8.0))
    if stype == "M":
        fd = min(max(2.0 * max(age, 1.0) ** 0.5, 0.5), 50.0)
        f_pen = math.tanh((fd - 2.0) / 1.2) * 0.5 + 0.5
    else:
        f_pen = 1.0
    if "Sirius" in name:
        return 0.04
    return min(max(type_base * age_f * f_pen
                   + (0.10 if has_planet else 0.0), 0.0), 1.0)


class TestNearestStars(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ranked = sorted(
            ((s[0], score_star(s)) for s in NEAREST_STARS),
            key=lambda x: -x[1])

    def test_twelve_systems_all_within_12_ly(self):
        self.assertEqual(len(NEAREST_STARS), 12)
        self.assertTrue(all(s[1] < 12.0 for s in NEAREST_STARS))

    def test_readme_scores_reproduce_exactly(self):
        scores = dict(self.ranked)
        self.assertAlmostEqual(scores["Tau Ceti"], 0.716, delta=0.001)
        self.assertAlmostEqual(scores["Alpha Centauri B"], 0.676,
                               delta=0.001)
        self.assertAlmostEqual(scores["Ross 128"], 0.583, delta=0.001)

    def test_ross_128_is_fourth_not_third(self):
        # FLAG (minor): README lists Tau Ceti, then Alpha Centauri
        # B, then Ross 128, but Alpha Centauri A (0.643) ranks
        # third; Ross 128 is fourth -- though it is the best M
        # dwarf, as claimed.  Scores are a hardcoded type_base x
        # age_factor x flare_penalty + 0.10 planet bonus, with a
        # Sirius override to 0.04.
        names = [n for n, _ in self.ranked]
        self.assertEqual(names[:4], ["Tau Ceti", "Alpha Centauri B",
                                     "Alpha Centauri A", "Ross 128"])
        m_scores = {s[0]: score_star(s) for s in NEAREST_STARS
                    if s[2] == "M"}
        self.assertEqual(max(m_scores, key=m_scores.get), "Ross 128")
        self.assertEqual(dict(self.ranked)["Sirius A"], 0.04)


@unittest.skipUnless(_SCRIPT.is_file(), "fetched suite script absent")
class TestScriptTextFlags(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = _SCRIPT.read_text(encoding="utf-8")

    def test_no_bootstrap_and_hardcoded_parameters(self):
        # FLAG: README reproducibility section claims a bootstrap
        # null per run and "no hardcoded parameters"; neither
        # holds -- "bootstrap" never appears, and the IMF weights,
        # ranges and thresholds are literals throughout.
        self.assertNotIn("bootstrap", self.src.lower())
        self.assertIn("p=[0.15, 0.20, 0.65]", self.src)
        self.assertIn('OUTPUT_DIR = "/content/"', self.src)

    def test_output_files_differ_from_readme(self):
        # FLAG: README promises exp_0.png through exp_7.png; the
        # presets are exps 0-5 and 7, and Exp 6 writes only
        # exp_6_sweep.png (no exp_6.png).  It also writes per-exp
        # stats JSON and nearest_stars_results.json, unlisted.
        presets_block = self.src.split("PRESETS = [")[1].split("]")[0]
        exps = [int(x) for x in
                re.findall(r'"exp": (\d+)', presets_block)]
        self.assertEqual(exps, [0, 1, 2, 3, 4, 5, 7])
        self.assertIn("exp_6_sweep.png", self.src)
        self.assertIn("nearest_stars_results.json", self.src)
        self.assertIn("all_experiments_summary.json", self.src)


@unittest.skipUnless(_KDWARF_JSON.is_file(), "fetched entry JSON absent")
class TestKdwarfEntryJson(unittest.TestCase):
    def test_entry_exp5_duplicates_exp1_and_contradicts_readme(self):
        # FLAG: data/entries/C9-2026-ASTROBIO-006-KDWARF.json
        # (which cites the missing final.py) records Exp 5 as an
        # exact copy of Exp 1 (65.25%, M=75.6%), while the README
        # table gives Exp 5 as 8.96%, K=60.6%, M=0.0% and the
        # entry's own key_finding quotes that refined figure.
        # Neither matches the v1.5.0 script (see TRUE_TABLE).
        data = json.loads(_KDWARF_JSON.read_text(encoding="utf-8"))
        by_exp = {e["exp"]: e for e in data["experiments"]}
        for key in ("yield_pct", "K_pct", "FG_pct", "M_pct",
                    "mean_age_gyr"):
            self.assertEqual(by_exp[5][key], by_exp[1][key])
        self.assertNotEqual(by_exp[5]["yield_pct"],
                            README_TABLE[5][0])
        self.assertIn("60.6% K", data["key_finding"])


if __name__ == "__main__":
    unittest.main()
