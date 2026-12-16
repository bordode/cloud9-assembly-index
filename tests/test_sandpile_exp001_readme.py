"""Worked experiment for docs/README_C9-2026-PHYS-006-EXP-001.md.

What this computes
------------------
Reimplements, exactly as specified in the companion results file
(data/entries/C9-2026-PHYS-006-EXP-001_results.json), Dhar's Abelian
sandpile on a 48x48 grid: critical height z_c = 4, open boundaries
(grains toppling off an edge are lost), one grain added at the centre
(24, 24) per step, parallel (vectorized) toppling -- a site with
z >= 4 sends one grain to each of its four neighbours and keeps z-4 --
5,000 burn-in grains then 15,000 measurement grains.  Avalanche size
is the total number of toppling events triggered by one added grain
(zero-toppling grains are not recorded).  With that definition every
headline number reproduces EXACTLY and deterministically (no random
numbers are used anywhere, despite the recorded seed 42): 4,799
avalanches, max 14,454, mean 550.004..., median 13, and tau =
1.221881... from a least-squares fit to a 20-bin log-spaced histogram
(pdf-normalized) -- a fit method stated nowhere in the README, JSON or
spec, recovered here by matching the printed value.

It also checks the model's checkable substrate directly: the Abelian
property (sequential toppling in random orders and parallel toppling
give identical final configurations AND identical per-site toppling
counts), grain conservation in the interior versus dissipation at
edges/corners, exact grain accounting over the full run (20,000 added
= 4,884 retained + 15,116 lost off the boundary), stability of the
final configuration (all heights 0..3, mean height 2.1198), the
sandpile-group identity element on small grids, and the internal
arithmetic of the memristor spec (conductances/resistances, pulse
voltages, currents, pulse energy) in
docs/C9-2026-PHYS-006-EXP-001_memristor_spec.md.

What this does NOT show
-----------------------
Anything about memristor hardware.  By the JSON's own status this is
"COMPLETED (Simulation)"; fabrication is listed under Next Steps, so
no TiO2 device, crossbar, conductance state, switching threshold or
current transient has been measured, and the spec's device numbers
(G_on, G_off, V_th, 100 ns pulses, 10 uA detection) are proposals
checked here only for internal arithmetic, not against any datasheet.
The tau = 1.25 "theory" value is taken as the README states it; this
test does not derive the 2D sandpile exponent, and the fitted tau is
shown to be estimator-dependent (see FLAGs).  Self-organized
criticality in the simulation is supported only to the extent that
the driven model reaches a stationary, heavy-tailed avalanche
distribution without parameter tuning; the neuronal-avalanche,
"avalanche computer" and stabilizer-code implications are not
computable from anything in the repo.  The listed figure
(C9-2026-PHYS-006-EXP-001_figure.png) was not found in docs/,
data/entries/, data/ or figures/ on master (2026-12-16), so its
4 panels cannot be checked at all.
"""

import json
import math
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
# Repo layout first (test assumed at <repo>/tests/), then the sandbox
# fallback preserving repo-relative paths under ../sources/.
_REPO_ROOT = _HERE.parent
_FALLBACK_ROOT = _HERE.parent / "sources" / "sandpile-exp-001"

README_REL = "docs/README_C9-2026-PHYS-006-EXP-001.md"
SPEC_REL = "docs/C9-2026-PHYS-006-EXP-001_memristor_spec.md"
RESULTS_REL = "data/entries/C9-2026-PHYS-006-EXP-001_results.json"


def load_source(rel_path):
    for root in (_REPO_ROOT, _FALLBACK_ROOT):
        path = root / rel_path
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        rel_path + " not found under " + str(_REPO_ROOT)
        + " or " + str(_FALLBACK_ROOT))


# --- Sandpile core -----------------------------------------------------

def topple_step(z):
    """One parallel toppling sweep; returns (new_z, toppling_mask)."""
    top = z >= 4
    out = z - 4 * top
    out[1:, :] += top[:-1, :]
    out[:-1, :] += top[1:, :]
    out[:, 1:] += top[:, :-1]
    out[:, :-1] += top[:, 1:]
    return out, top


def stabilize_parallel(z):
    """Stabilize by parallel sweeps; return (final, odometer)."""
    z = z.astype(np.int64).copy()
    odometer = np.zeros_like(z)
    while True:
        z, top = topple_step(z)
        if not top.any():
            return z, odometer
        odometer += top


def stabilize_sequential(z, rng):
    """Stabilize one toppling at a time, random choice among unstable
    sites; return (final, odometer)."""
    z = z.astype(np.int64).copy()
    odometer = np.zeros_like(z)
    n = z.shape[0]
    while True:
        unstable = np.argwhere(z >= 4)
        if len(unstable) == 0:
            return z, odometer
        i, j = unstable[rng.integers(len(unstable))]
        z[i, j] -= 4
        odometer[i, j] += 1
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < n and 0 <= nj < n:
                z[ni, nj] += 1
            # else: grain falls off the open boundary (dissipation)


def run_experiment(n=48, burn_in=5000, measurement=15000):
    """The README/JSON protocol, verbatim.  Deterministic: centre
    drive, no randomness, so the recorded seed 42 is never used."""
    z = np.zeros((n, n), dtype=np.int64)
    sizes, distinct = [], []
    lost = 0
    for grain in range(burn_in + measurement):
        z[n // 2, n // 2] += 1
        total = 0
        touched = np.zeros((n, n), dtype=bool)
        while True:
            z, top = topple_step(z)
            if not top.any():
                break
            total += int(top.sum())
            touched |= top
            # Each boundary toppling loses one grain per missing
            # neighbour (corners lose two).
            lost += int(top[0, :].sum() + top[-1, :].sum()
                        + top[:, 0].sum() + top[:, -1].sum())
        if grain >= burn_in and total > 0:
            sizes.append(total)
            distinct.append(int(touched.sum()))
    return {
        "sizes": np.array(sizes, dtype=float),
        "distinct": np.array(distinct, dtype=float),
        "final": z,
        "lost": lost,
    }


def tau_log_binned(sizes, bins=20):
    """Least-squares slope of log10(pdf) vs log10(size) over `bins`
    log-spaced bins from 1 to max(sizes); tau = -slope.  This is the
    (undocumented) estimator that reproduces the printed 1.221881..."""
    edges = np.logspace(0, math.log10(sizes.max()), bins)
    hist, edges = np.histogram(sizes, bins=edges)
    centres = np.sqrt(edges[:-1] * edges[1:])
    pdf = hist / (len(sizes) * np.diff(edges))
    mask = hist > 0
    slope, _ = np.polyfit(np.log10(centres[mask]),
                          np.log10(pdf[mask]), 1)
    return -slope


class TestReadmeJsonSpecConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.spec = load_source(SPEC_REL)
        cls.entry = json.loads(load_source(RESULTS_REL))

    def test_headline_numbers_agree(self):
        res = self.entry["results"]
        self.assertEqual(res["avalanches_recorded"], 4799)
        self.assertEqual(res["max_avalanche_size"], 14454)
        self.assertAlmostEqual(res["mean_avalanche_size"],
                               550.0043759116483, places=12)
        self.assertEqual(res["median_avalanche_size"], 13.0)
        self.assertAlmostEqual(res["power_law_exponent_tau"],
                               1.2218811354152987, places=15)
        for text in ("**1.222**", "4,799", "14,454", "| 550 |",
                     "48", "CONFIRMED"):
            self.assertIn(text, self.readme)
        self.assertIn("1.222", self.spec)
        self.assertIn("1.250", self.spec)

    def test_parameters_agree(self):
        par = self.entry["simulation_parameters"]
        self.assertEqual(par["N"], 48)
        self.assertEqual(par["z_c"], 4)
        self.assertEqual(par["burn_in_grains"], 5000)
        self.assertEqual(par["measurement_grains"], 15000)
        self.assertEqual(par["total_grains"], 20000)
        self.assertEqual(par["burn_in_grains"]
                         + par["measurement_grains"],
                         par["total_grains"])
        self.assertIn("open", par["boundary_condition"])
        self.assertIn("(N//2, N//2)", par["drive_protocol"])
        self.assertIn("48", self.entry["hardware_mapping"]["grid_size"])
        self.assertIn("z_c = 4", self.spec)
        self.assertIn("WL[24], BL[24]", self.spec)  # centre = 48//2

    def test_deviation_arithmetic(self):
        res = self.entry["results"]
        self.assertEqual(res["theoretical_tau"], 1.25)
        self.assertAlmostEqual(
            res["deviation_from_theory"],
            abs(res["power_law_exponent_tau"] - 1.25), places=15)
        pct = res["deviation_from_theory"] / 1.25 * 100
        self.assertAlmostEqual(pct, 2.2495091667761002, places=12)
        # FLAG (rounding): README prints "2.2% deviation"; the true
        # figure is 2.2495...%, i.e. 2.2% only by truncation (standard
        # rounding to 1 d.p. is also 2.2, since 2.2495 < 2.25 -- but
        # it sits a hair below the boundary; asserted as computed).
        self.assertIn("2.2% deviation", self.readme)
        self.assertLess(pct, 2.25)
        self.assertGreater(pct, 2.24)

    def test_files_table_and_locations(self):
        # FLAG (locations): the README Files table gives bare
        # filenames with no paths.  In the repo the spec sits beside
        # the README in docs/, but the results JSON is in
        # data/entries/, and the figure PNG was not found in docs/,
        # data/entries/, data/ or figures/ on master (2026-12-16) --
        # so the "4-panel visualization" cannot be verified.
        for name in ("C9-2026-PHYS-006-EXP-001_results.json",
                     "C9-2026-PHYS-006-EXP-001_figure.png",
                     "C9-2026-PHYS-006-EXP-001_memristor_spec.md"):
            self.assertIn(name, self.readme)
            self.assertIn(name, self.entry["artifacts"])

    def test_simulation_not_hardware(self):
        # FLAG (overstatement): README says "CONFIRMED" and Cluster 4
        # claims SOC "can be engineered in neuromorphic hardware",
        # but the JSON status is simulation-only and fabrication is a
        # next step.  No physical memristor was measured.
        self.assertEqual(self.entry["status"], "COMPLETED (Simulation)")
        self.assertIn("Fabricate or procure", self.readme)
        self.assertIn("Simulated memristor crossbar",
                      self.entry["hardware_mapping"]["platform"])

    def test_encoding_mojibake_in_markdown(self):
        # FLAG (encoding): both .md files carry double-encoded UTF-8
        # ("tau" rendered as two mojibake characters, likewise the
        # check marks and multiplication signs), while the JSON has
        # proper Unicode.  Asserted as the true fetched state.
        self.assertNotIn("τ", self.readme)
        self.assertNotIn("τ", self.spec)
        self.assertIn("τ", json.dumps(self.entry, ensure_ascii=False))


class TestFullRunReproduction(unittest.TestCase):
    """One full 20,000-grain run, shared by the tests below (~5-10 s
    in NumPy, consistent with the claimed ~5 s CPU runtime; timing
    itself is not asserted, being machine-dependent)."""

    @classmethod
    def setUpClass(cls):
        cls.result_run = run_experiment()
        cls.sizes = cls.result_run["sizes"]

    def test_avalanche_statistics_exact(self):
        s = self.sizes
        self.assertEqual(len(s), 4799)
        self.assertEqual(s.max(), 14454)
        self.assertEqual(s.min(), 1)
        self.assertAlmostEqual(s.mean(), 550.0043759116483, places=12)
        self.assertEqual(np.median(s), 13.0)
        self.assertEqual(int(s.sum()), 2639471)  # total topplings
        # 10,201 of 15,000 measurement grains triggered no avalanche
        # at all; only 31.99% are recorded.  The README does not
        # mention the zero-avalanche majority.
        self.assertEqual(15000 - len(s), 10201)
        self.assertAlmostEqual(len(s) / 15000, 0.3199333333, places=9)
        # Heavy tail as claimed: mean/median ratio ~42.
        self.assertAlmostEqual(s.mean() / np.median(s),
                               42.308028916280634, places=9)

    def test_tau_reproduces_with_inferred_estimator(self):
        tau = tau_log_binned(self.sizes, bins=20)
        self.assertAlmostEqual(tau, 1.2218811354152987, places=12)
        # FLAG (undocumented, estimator-dependent): no file states
        # the fit method, bin count, fit range, or how the JSON's
        # "+/- 0.03" was obtained.  Other standard estimators on the
        # SAME data give materially different tau, all asserted here:
        s = self.sizes
        # Clauset-style discrete MLE, x_min = 1: tau = 1.2573,
        # actually closer to the stated theory 1.25 than 1.222 is.
        mle = 1 + len(s) / np.sum(np.log(s / 0.5))
        self.assertAlmostEqual(mle, 1.257274842083653, places=12)
        # MLE with x_min = 100 (tail only): tau = 1.4727.
        tail = s[s >= 100]
        mle_tail = 1 + len(tail) / np.sum(np.log(tail / 99.5))
        self.assertAlmostEqual(mle_tail, 1.472714011316656, places=12)
        # CCDF slope over sizes 10..1000: tau = 1.2895.
        xs = np.sort(np.unique(s))
        ccdf = np.array([(s >= x).mean() for x in xs])
        mask = (xs >= 10) & (xs <= 1000)
        slope, _ = np.polyfit(np.log10(xs[mask]),
                              np.log10(ccdf[mask]), 1)
        self.assertAlmostEqual(1 - slope, 1.2895116849023285, places=12)
        # So "EXCELLENT (2.2% deviation)" is a property of the chosen
        # estimator as much as of the data: estimates span 1.22-1.47.
        self.assertLess(tau, 1.25)
        self.assertGreater(mle_tail, 1.4)

    def test_orders_of_magnitude_and_cutoff_wording(self):
        s = self.sizes
        # "4 orders of magnitude": log10(14454/1) = 4.16.  True as a
        # size RANGE; the spec's "3+ decades" for the power-law fit
        # is the more careful statement.
        self.assertAlmostEqual(math.log10(s.max() / s.min()),
                               4.159988050381987, places=12)
        # FLAG (units/cutoff): README calls the max "14,454 cells"
        # with cutoff "~N^2", but N^2 = 2,304 cells is the whole
        # grid.  14,454 is a count of toppling EVENTS (sites topple
        # repeatedly), 6.27 x N^2.  The largest number of DISTINCT
        # cells in any avalanche is 2,194 = 0.952 x N^2, which is
        # what "~N^2 finite-size cutoff" actually describes.
        self.assertEqual(48 * 48, 2304)
        self.assertAlmostEqual(s.max() / 2304, 6.2734375, places=12)
        distinct = self.result_run["distinct"]
        self.assertEqual(distinct.max(), 2194)
        self.assertLessEqual(distinct.max(), 2304)
        self.assertAlmostEqual(distinct.max() / 2304,
                               0.9522569444444444, places=12)
        self.assertAlmostEqual(distinct.mean(), 243.82975619920816,
                               places=12)

    def test_grain_accounting_and_final_state(self):
        final = self.result_run["final"]
        # Exact conservation-with-dissipation: every one of the
        # 20,000 added grains is either still on the grid or was
        # lost off the open boundary.
        self.assertEqual(int(final.sum()), 4884)
        self.assertEqual(self.result_run["lost"], 15116)
        self.assertEqual(int(final.sum()) + self.result_run["lost"], 20000)
        # Final configuration is stable and near the known critical
        # mean height (~2.12 for the 2D ASM): heights 0..3 only.
        self.assertGreaterEqual(final.min(), 0)
        self.assertLessEqual(final.max(), 3)
        self.assertAlmostEqual(final.mean(), 2.1197916666666665,
                               places=15)
        self.assertEqual(np.bincount(final.ravel(), minlength=4)
                         .tolist(), [182, 360, 762, 1000])

    def test_deterministic_seed_irrelevant(self):
        # FLAG (reproducibility metadata): JSON records seed 42 and
        # "reproducible": true.  Reproduction is exact, but because
        # the centre drive is deterministic -- no RNG is used, so the
        # seed is meaningless.  A short rerun confirms determinism.
        a = run_experiment(n=16, burn_in=200, measurement=500)
        b = run_experiment(n=16, burn_in=200, measurement=500)
        self.assertTrue(np.array_equal(a["sizes"], b["sizes"]))
        self.assertTrue(np.array_equal(a["final"], b["final"]))


class TestAbelianPropertyAndConservation(unittest.TestCase):
    def test_order_independence(self):
        # The property the README/spec rely on for parallel toppling:
        # final configuration and per-site toppling counts
        # (odometer) are independent of toppling order.
        rng = np.random.default_rng(20261216)
        for trial in range(6):
            n = 9
            z0 = rng.integers(0, 12, size=(n, n))
            final_p, odo_p = stabilize_parallel(z0)
            for order in range(3):
                final_s, odo_s = stabilize_sequential(
                    z0, np.random.default_rng(1000 * trial + order))
                self.assertTrue(np.array_equal(final_p, final_s))
                self.assertTrue(np.array_equal(odo_p, odo_s))
            self.assertLessEqual(final_p.max(), 3)

    def test_interior_conservation_edge_dissipation(self):
        # Interior toppling conserves grains exactly.
        z = np.zeros((5, 5), dtype=np.int64)
        z[2, 2] = 4
        final, odo = stabilize_parallel(z)
        self.assertEqual(int(final.sum()), 4)
        self.assertEqual(int(odo.sum()), 1)
        # Edge (non-corner) toppling loses exactly 1 grain.
        z = np.zeros((5, 5), dtype=np.int64)
        z[0, 2] = 4
        final, _ = stabilize_parallel(z)
        self.assertEqual(int(final.sum()), 3)
        # Corner toppling loses exactly 2 grains.
        z = np.zeros((5, 5), dtype=np.int64)
        z[0, 0] = 4
        final, _ = stabilize_parallel(z)
        self.assertEqual(int(final.sum()), 2)
        # Accounting identity on a random pile: initial = final +
        # grains lost, where loss counts missing neighbours of every
        # boundary toppling in the odometer.
        rng = np.random.default_rng(7)
        z0 = rng.integers(0, 20, size=(8, 8))
        final, odo = stabilize_parallel(z0)
        lost = int(odo[0, :].sum() + odo[-1, :].sum()
                   + odo[:, 0].sum() + odo[:, -1].sum())
        self.assertEqual(int(z0.sum()), int(final.sum()) + lost)

    def test_recurrent_configurations_not_unique(self):
        # FLAG (unique attractor): README Key Finding 4 and the spec
        # call the critical state "a recurrent configuration -- unique
        # attractor".  Recurrent configurations form the sandpile
        # GROUP and are anything but unique: on a 2x2 open grid there
        # are already 192 of them (determinant of the reduced
        # Laplacian, Matrix-Tree theorem), 100,352 on 3x3.
        for n, expected in ((2, 192), (3, 100352)):
            lap = np.zeros((n * n, n * n))
            for i in range(n):
                for j in range(n):
                    k = i * n + j
                    lap[k, k] = 4
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ni, nj = i + di, j + dj
                        if 0 <= ni < n and 0 <= nj < n:
                            lap[k, ni * n + nj] -= 1
            self.assertEqual(round(np.linalg.det(lap)), expected)
        # The group identity on 3x3 (stabilize(2c - stabilize(2c)),
        # c = all-3s) is a recurrent configuration, is idempotent
        # under sandpile addition, and adding one grain gives a
        # DIFFERENT recurrent configuration -- so the attractor set
        # has many elements even before counting all 100,352.
        c = np.full((3, 3), 3)
        identity, _ = stabilize_parallel(2 * c - stabilize_parallel(2 * c)[0])
        self.assertEqual(identity.tolist(),
                         [[2, 1, 2], [1, 0, 1], [2, 1, 2]])
        doubled, _ = stabilize_parallel(2 * identity)
        self.assertTrue(np.array_equal(doubled, identity))
        bumped = identity.copy()
        bumped[0, 0] += 1
        other, _ = stabilize_parallel(bumped)
        self.assertFalse(np.array_equal(other, identity))


class TestMemristorSpecArithmetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = load_source(SPEC_REL)
        cls.entry = json.loads(load_source(RESULTS_REL))

    def test_conductance_resistance_arithmetic(self):
        # Spec: G_on = 10.0 kOhm^-1, G_off = 0.1 kOhm^-1.
        g_on = 10.0e-3   # siemens
        g_off = 0.1e-3
        self.assertAlmostEqual(1 / g_on, 100.0)      # 100 ohm LRS
        self.assertAlmostEqual(1 / g_off, 10000.0)   # 10 kohm HRS
        self.assertAlmostEqual(g_on / g_off, 100.0)  # ON/OFF ratio
        self.assertIn("10.0", self.spec)
        self.assertIn("0.1", self.spec)
        # FLAG (normalization): spec defines height as G/G_max
        # (so <= 1 by construction) yet sets the threshold
        # "G_th = 4.0 (normalized)".  If G_max = G_on, the normalized
        # threshold corresponding to z_c = 4 on a 0..4 height scale
        # would be 4/4 = 1.0 of full scale (or G_th/G_on = 0.4 if
        # G_th = 4 kOhm^-1) -- never 4.0.  The height scale and the
        # conductance scale are conflated.
        self.assertAlmostEqual(4.0 / 10.0, 0.4)
        self.assertIn("G_th  =  4.0  (normalized", self.spec)

    def test_pulse_voltages_and_energy(self):
        # Spec protocol: V_pulse = 0.3V x z_c for grain addition.
        self.assertAlmostEqual(0.3 * 4, 1.2)
        # FLAG (drive): that equals the stated V_th ~ 1.2V, so a
        # single "add one grain" pulse is already at the switching
        # threshold; and multiplying by z_c makes one pulse worth a
        # full toppling unit, not one grain (1/4 of threshold on the
        # height scale would be 0.3V).  V_reset = 1.5V and
        # V_form = 2.5V at least order correctly above V_th.
        self.assertLess(1.2, 1.5)
        self.assertLess(1.5, 2.5)
        # Pulse energy at V_th into G_on for the stated 100 ns:
        # P = V^2 G = 14.4 mW, E = 1.44 nJ.  (No energy is claimed
        # in the spec; this is the implied scale.)
        energy_nj = 1.2 ** 2 * 10.0e-3 * 100e-9 * 1e9
        self.assertAlmostEqual(energy_nj, 1.44, places=12)

    def test_detection_current_threshold(self):
        # FLAG (readout): "I_switch > 10 uA indicates RESET", but at
        # V_reset = 1.5V even the OFF state draws 150 uA and the ON
        # state 15 mA -- both far above 10 uA, so the stated
        # threshold cannot by itself distinguish a RESET event from
        # ordinary conduction.  No read voltage is specified that
        # would fix this (it would need to be < 0.1V for the OFF
        # current to fall below 10 uA).
        i_on_ua = 1.5 * 10.0e-3 * 1e6
        i_off_ua = 1.5 * 0.1e-3 * 1e6
        self.assertAlmostEqual(i_on_ua, 15000.0)
        self.assertAlmostEqual(i_off_ua, 150.0)
        self.assertGreater(i_off_ua, 10.0)
        self.assertAlmostEqual(10e-6 / 0.1e-3, 0.1)  # max read volts

    def test_reset_mapping_not_exact_toppling(self):
        # FLAG (mapping): spec toppling is "RESET: conductance drops
        # G_on -> G_off", i.e. height resets to (near) zero.  Sandpile
        # toppling subtracts exactly 4 and KEEPS the remainder: a
        # site at height 7 goes to 3, not 0.  Whenever a site exceeds
        # threshold by more than the incoming grain -- routine in
        # large avalanches -- the hardware mapping as written does
        # not implement "the exact update rules" the spec claims.
        z = np.zeros((5, 5), dtype=np.int64)
        z[2, 2] = 7
        after_one, top = topple_step(z)
        self.assertTrue(top[2, 2])
        self.assertEqual(int(after_one[2, 2]), 3)  # not G_off ~ 0
        self.assertIn("exact update rules", self.spec)

    def test_protocol_counts_and_array_size(self):
        # 48x48 = 2,304 cells; word/bit lines 0..47; scalable
        # 256x256 = 65,536.  Spec Phase 2 repeats 20,000 times --
        # the TOTAL grain count, with no burn-in/measurement split,
        # so as written the hardware protocol would record avalanches
        # during the 5,000-grain transient the simulation discards.
        self.assertEqual(48 * 48, 2304)
        self.assertEqual(256 * 256, 65536)
        self.assertIn("REPEAT 20,000 times", self.spec)
        # "after burn-in" appears only in Expected Signatures; the
        # Phase 2 protocol itself has no burn-in/measurement split.
        self.assertIn("after burn-in", self.spec)
        protocol = self.spec.split("Phase 2")[1].split("Phase 3")[0]
        self.assertNotIn("burn", protocol.lower())
        # Settling wait alone: 20,000 x 10 us = 0.2 s, before reads.
        self.assertAlmostEqual(20000 * 10e-6, 0.2)
        # Expected-signature band contains the simulated tau.
        self.assertIn("1.20", self.spec)
        self.assertLess(1.20, 1.2218811354152987)
        self.assertLess(1.2218811354152987, 1.30)


if __name__ == "__main__":
    unittest.main()
