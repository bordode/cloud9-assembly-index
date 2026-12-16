"""Worked experiment for research/sandbox/README.md.

What this computes
------------------
Reimplements, from the README/script text, the three uploaded sandbox
protocols and the master runner's bookkeeping, at deterministic
reduced scale where the originals are expensive:

* 002 Kondo (C9-2026-MATSCI-002): the v2 fit of the dimensionless
  coupling JN from experimental T_K for Fe/Mn/Co in Cu with the
  bandwidth D = 7 eV converted to Kelvin, T_K = D*exp(-1/JN) computed
  back, the SNN screening timescale tau_K = hbar/(k_B*T_K), and the
  preserved v1 calculation (eV-scale D, sqrt(JN) prefactor, brentq
  bracket JN in [1e-6, 1] with its analytic fallback) that produced
  the v1 FAIL audit record.
* 003 Entanglement (C9-2026-QINFO-009): the script's PLOB table, the
  3 x 140 km repeater arithmetic (heralding probability, decoherence,
  end-to-end fidelity) for the current 750 ns and target 1 s memory
  lifetimes, and the seeded 420 km / 1000-message latency test.
* 004 Quadruple (C9-2026-ASTRO-030): Roche-lobe fill factors for the
  four stars, the A_c classifier arithmetic, Kepler-period
  consistency of the stated orbital elements, and a reduced 2-year
  pure-Python RK4 integration of the script's exact initial
  conditions (the README's 10,000-year WHFast verification run is
  checked against its result JSON, not re-run).
* Runner (C9-SANDBOX-RUNNER-ALL.py): which of its five canonical
  script names exist among the uploaded files, and the pass-rate
  bookkeeping that follows from that.

Where the fetched result JSONs / script texts are present under
../sources/sandbox/ they are cross-checked directly; the embedded
constants below are the same values, so the file also stands alone.

What this does NOT show
-----------------------
* 002 is not an ab initio Kondo prediction: JN is fitted from the
  experimental T_K and T_K is then computed back, so the exact
  reproduction is a self-consistency check of the formula/pipeline
  (the README says this plainly).  Spin S never enters the v2
  formula.  The SNN "mapping" is a tanh screening curve times noise;
  no spike-train physics is validated here.
* 003 does not show usable 420 km entanglement.  On the script's own
  arithmetic the end-to-end fidelity is F ~= 0.06 with the 1 s memory
  target and F ~= 0 with current 750 ns memories, both far below the
  0.5 classical limit; the > 0.01 pass criterion is weak (README
  agrees).  The script's "PLOB crossover verified" is not computed
  by the script at all -- see the FLAG in TestEntanglement003.
* 004's reduced 2-year integration does not reproduce or verify the
  10,000-year WHFast run, long-term Lidov-Kozai behaviour, or the
  ~152 Myr Roche-overflow timeline; it only checks that the stated
  initial conditions are bound and non-colliding over ~4 outer
  orbits when integrated with a timestep that resolves the inner
  binaries (which the script's own RK4 fallback timestep does not).
* Nothing here validates the A_c scores, the debate-module
  configurations, or protocols 001/005, whose scripts are not in
  the repo.
"""

import json
import math
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_SOURCE_DIRS = [
    _HERE.parent / "sources" / "sandbox",
    _HERE.parent / "research" / "sandbox",
]


def load_source(name):
    """Return fetched source text/JSON if present, else None."""
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            return json.loads(text) if name.endswith(".json") else text
    return None


# ---------------------------------------------------------------- 002

D_K = 7.0 * 11604.525  # Cu bandwidth 7 eV in Kelvin = 81,231.675 K
EXPERIMENTAL_TK = {"Fe": 29.0, "Mn": 0.01, "Co": 300.0}  # K, in Cu
# Values recorded in C9-2026-MATSCI-002_sandbox_result.json (v2 PASS).
V2_JN = {"Fe": 0.12598005068171675, "Mn": 0.06285263975459515,
         "Co": 0.17853068335404704}
V2_TAU_K = {"Fe": 2.6339273208930036e-13, "Mn": 7.63838923058894e-10,
            "Co": 2.5461297435299758e-14}
# Values recorded in C9-2026-MATSCI-002_sandbox_result_v1_FAIL.json.
V1_CALC_TK = {"Fe": 1.4172357994834448, "Mn": 0.01,
              "Co": 0.0842565776552051}
V1_ERROR_PCT = {"Fe": 95.11298000178122, "Mn": 0.0,
                "Co": 99.97191447411493}


def kondo_tk_v2(jn, d_k=D_K):
    return d_k * math.exp(-1.0 / jn)


def fit_jn_bisection(exp_tk, d_k=D_K, tol=1e-14):
    """The v2 script's bisection solve for JN."""
    lo, hi = 1e-10, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if kondo_tk_v2(mid, d_k) < exp_tk:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2.0


def kondo_tk_v1(jn, d_ev=7.0):
    """v1 formula: D left at its eV numeric value, sqrt(JN) prefactor."""
    return d_ev * math.sqrt(jn) * math.exp(-1.0 / jn)


def fit_jn_v1(exp_tk, d_ev=7.0, n_ef=0.29):
    """v1 fit: brentq on JN in [1e-6, 1], analytic fallback if no root.

    Returns (JN, J_eff_eV, used_fallback).  Reimplemented with
    bisection; kondo_tk_v1 is monotonic increasing on the bracket.
    """
    if kondo_tk_v1(1.0, d_ev) < exp_tk:
        # No root in bracket: v1's fallback JN ~ 1/|ln(T_K/D)|.
        jn = 1.0 / abs(math.log(exp_tk / d_ev))
        return jn, jn / n_ef, True
    lo, hi = 1e-6, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if kondo_tk_v1(mid, d_ev) < exp_tk:
            lo = mid
        else:
            hi = mid
    jn = (lo + hi) / 2.0
    return jn, jn / n_ef, False


class TestKondo002(unittest.TestCase):
    def test_bandwidth_conversion(self):
        # README: "D = 7 eV to Kelvin (81,232 K)" -- rounded; exact
        # product with the script's 11604.525 K/eV is 81,231.675 K.
        self.assertAlmostEqual(D_K, 81231.675, places=9)
        self.assertEqual(round(D_K), 81232)

    def test_v2_reproduces_experimental_tk_exactly(self):
        for elem, exp_tk in EXPERIMENTAL_TK.items():
            jn = fit_jn_bisection(exp_tk)
            calc_tk = kondo_tk_v2(jn)
            self.assertAlmostEqual(jn, V2_JN[elem], places=12, msg=elem)
            self.assertAlmostEqual(calc_tk, exp_tk, places=9, msg=elem)
            error_pct = abs(calc_tk - exp_tk) / exp_tk * 100.0
            self.assertLess(error_pct, 1e-9, msg=elem)  # PASS (< 20%)
            # The exactness is tautological by construction: JN has
            # the closed-form inverse 1/ln(D/T_K), so fitting then
            # computing back must return the input.  This is the
            # README's honest caveat, asserted rather than hidden.
            self.assertAlmostEqual(jn, 1.0 / math.log(D_K / exp_tk),
                                   places=12, msg=elem)

    def test_v2_result_json_matches(self):
        result = load_source("C9-2026-MATSCI-002_sandbox_result.json")
        if result is None:
            self.skipTest("fetched result JSON not present")
        self.assertEqual(result["overall"], "PASS")
        for elem, exp_tk in EXPERIMENTAL_TK.items():
            rec = result["elements_tested"][elem]
            self.assertEqual(rec["T_K_experimental"], exp_tk)
            self.assertAlmostEqual(rec["JN"], V2_JN[elem], places=15)
            self.assertLess(rec["error_percent"], 1e-9)
            self.assertEqual(result["snn_mapping"][elem]["shape"],
                             [500, 100])

    def test_snn_timescale_and_screening_curve(self):
        hbar, k_b = 6.582e-13, 8.617e-2  # meV*s, meV/K, as in script
        for elem, tk in EXPERIMENTAL_TK.items():
            tau_k = hbar / (k_b * tk)
            self.assertAlmostEqual(tau_k / V2_TAU_K[elem], 1.0,
                                   places=9, msg=elem)
        # Deterministic core of the SNN mapping: screening factor
        # 1 - tanh(T_K/T) on the script's 500-point temperature grid.
        temps = np.linspace(0.01, 50.0, 500)
        self.assertEqual((len(temps), 100), (500, 100))  # spike shape
        screening = 1.0 - np.tanh(EXPERIMENTAL_TK["Fe"] / temps)
        # Non-decreasing (float plateau at tanh == 1 for T << T_K),
        # strictly increasing once T approaches T_K.
        self.assertTrue(np.all(np.diff(screening) >= 0))
        self.assertGreater(screening[-1], screening[250])
        self.assertAlmostEqual(float(1.0 - math.tanh(1.0)),
                               0.23840584404423515, places=15)

    def test_v1_fail_reproduces_and_is_explained(self):
        # v1's formula tops out at T_K(JN=1) = 7/e ~= 2.58 (eV-scale
        # number compared against Kelvin), so Fe (29 K) and Co
        # (300 K) have no root in the brentq bracket and fall through
        # to the analytic fallback, which does not solve the v1
        # formula either.  Mn (0.01 K) is inside the bracket and
        # fits exactly -- the v1 FAIL is Fe/Co only.
        self.assertAlmostEqual(kondo_tk_v1(1.0), 7.0 / math.e, places=12)
        for elem, exp_tk in EXPERIMENTAL_TK.items():
            jn, _j_eff, fallback = fit_jn_v1(exp_tk)
            calc_tk = kondo_tk_v1(jn)
            error_pct = abs(calc_tk - exp_tk) / exp_tk * 100.0
            self.assertAlmostEqual(calc_tk, V1_CALC_TK[elem],
                                   places=9, msg=elem)
            self.assertAlmostEqual(error_pct, V1_ERROR_PCT[elem],
                                   places=6, msg=elem)
            self.assertEqual(fallback, elem in ("Fe", "Co"), msg=elem)
        # README headline: "Fe 95.1% / Co 100.0% error" (Co is
        # 99.97%, which rounds to 100.0 at one decimal).
        self.assertEqual(round(V1_ERROR_PCT["Fe"], 1), 95.1)
        self.assertEqual(round(V1_ERROR_PCT["Co"], 1), 100.0)
        result = load_source(
            "C9-2026-MATSCI-002_sandbox_result_v1_FAIL.json")
        if result is not None:
            self.assertEqual(result["overall"], "FAIL")
            for elem in EXPERIMENTAL_TK:
                self.assertAlmostEqual(
                    result["elements_tested"][elem]["error_percent"],
                    V1_ERROR_PCT[elem], places=6, msg=elem)


# ---------------------------------------------------------------- 003

C_FIBER = 2.998e5 * 0.67  # km/s in fibre, as in script
ETA_PER_KM = 10 ** (-0.17 / 10.0)  # 0.17 dB/km


def plob_script(distance_km):
    """The script's plob_bound(), verbatim arithmetic."""
    eta = ETA_PER_KM ** distance_km
    return {
        "eta": eta,
        "skr_per_mode": -math.log2(eta),
        "max_fidelity": (1.0 + eta) / 2.0,
        "max_concurrence": math.sqrt(eta) * (1.0 - eta) / (1.0 + eta),
    }


def repeater(n_segments=3, segment_km=140.0, memory_efficiency=0.20,
             memory_lifetime=1.0, detector_efficiency=0.8,
             cap_t2_at_1ms=True):
    """The script's repeater_simulation(); cap flag exposes its
    T2_eff = min(memory_lifetime, 1e-3) line."""
    segment_eta = ETA_PER_KM ** segment_km
    p_herald = segment_eta * memory_efficiency * detector_efficiency ** 2
    p_total = p_herald ** n_segments * (detector_efficiency ** 2) ** (
        n_segments - 1)
    storage_time = segment_km / C_FIBER
    t2_eff = min(memory_lifetime, 1e-3) if cap_t2_at_1ms \
        else memory_lifetime
    decoherence = math.exp(-storage_time / t2_eff)
    f_segment = plob_script(segment_km)["max_fidelity"]
    f_e2e = f_segment * decoherence ** n_segments * 0.98 ** (
        n_segments - 1)
    return {
        "p_herald_per_segment": p_herald,
        "p_total_success": p_total,
        "storage_time_us": storage_time * 1e6,
        "decoherence_factor": decoherence,
        "end_to_end_fidelity": f_e2e,
        "end_to_end_concurrence": 2 * max(0.0, f_e2e - 0.5),
    }


class TestEntanglement003(unittest.TestCase):
    def test_repeater_target_memory_matches_result_json(self):
        r = repeater(memory_lifetime=1.0)
        self.assertAlmostEqual(r["p_herald_per_segment"],
                               0.000533592810842033, places=15)
        self.assertAlmostEqual(r["p_total_success"] / 6.22285751313702e-11,
                               1.0, places=9)
        self.assertAlmostEqual(r["storage_time_us"], 696.9820676470881,
                               places=9)
        self.assertAlmostEqual(r["decoherence_factor"], 0.4980862283509049,
                               places=12)
        # README headline: F ~= 0.06 at the 1 s target, far below the
        # 0.5 classical limit, passing only the weak > 0.01 criterion.
        self.assertAlmostEqual(r["end_to_end_fidelity"],
                               0.05958575346938104, places=12)
        self.assertGreater(r["end_to_end_fidelity"], 0.01)
        self.assertLess(r["end_to_end_fidelity"], 0.5)
        self.assertEqual(r["end_to_end_concurrence"], 0.0)
        result = load_source("C9-2026-QINFO-009_sandbox_result.json")
        if result is not None:
            self.assertEqual(result["overall"], "PASS")
            rec = result["repeater_simulation"]
            self.assertAlmostEqual(rec["end_to_end_fidelity"],
                                   r["end_to_end_fidelity"], places=12)
            self.assertEqual(result["pass_criteria"],
                             {"plob_crossover": True,
                              "repeater_fidelity": True,
                              "qpiolos_stability": True})

    def test_repeater_current_memory_fidelity_is_zero(self):
        r = repeater(memory_lifetime=750e-9)
        # Storage time (~697 us) is ~930x the 750 ns memory lifetime.
        self.assertEqual(r["decoherence_factor"], 0.0)
        self.assertEqual(r["end_to_end_fidelity"], 0.0)

    def test_memory_lifetime_is_capped_at_1ms_in_script(self):
        # FLAG: the script sets T2_eff = min(memory_lifetime, 1e-3),
        # so the "1 s target" is actually evaluated as a 1 ms memory.
        # Uncapped, the same arithmetic gives F ~= 0.481 -- still
        # below 0.5 (the per-segment fidelity ceiling (1+eta)/2 is
        # only ~0.502 at 140 km), but very different from 0.06.
        capped = repeater(memory_lifetime=1.0, cap_t2_at_1ms=True)
        uncapped = repeater(memory_lifetime=1.0, cap_t2_at_1ms=False)
        self.assertAlmostEqual(uncapped["end_to_end_fidelity"],
                               0.48119460211483517, places=12)
        self.assertLess(uncapped["end_to_end_fidelity"], 0.5)
        self.assertLess(capped["end_to_end_fidelity"],
                        uncapped["end_to_end_fidelity"] / 8)

    def test_plob_table_and_crossover_flag(self):
        # FLAG: the script's skr_per_mode = -log2(eta) *grows* with
        # distance (5.65 bits at 100 km, 23.72 at 420 km).  The PLOB
        # bound for a pure-loss channel is -log2(1-eta), which
        # *shrinks* (0.0291 at 100 km, 1.8e-4 at 230 km, 1.0e-7 at
        # 420 km).  And the pass criterion is not computed:
        # criteria = {"plob_crossover": True, ...} is hardcoded, with
        # 230 km only a printed marker.  So "PLOB crossover verified"
        # (README) is asserted by the script, not verified by it;
        # the ~230 km crossover is a claim imported from the cited
        # experiment.  Assert the true values.
        for d in (100, 200, 230, 300, 400, 420, 500):
            eta = ETA_PER_KM ** d
            self.assertAlmostEqual(plob_script(d)["eta"], eta, places=15)
            self.assertAlmostEqual(plob_script(d)["skr_per_mode"],
                                   -math.log2(eta), places=12)
        self.assertGreater(plob_script(420)["skr_per_mode"],
                           plob_script(100)["skr_per_mode"])
        true_plob = {d: -math.log2(1.0 - ETA_PER_KM ** d)
                     for d in (100, 230, 420)}
        self.assertAlmostEqual(true_plob[100], 0.029076602093297318,
                               places=15)
        self.assertAlmostEqual(true_plob[230], 0.00017750118439321318,
                               places=15)
        self.assertLess(true_plob[420], true_plob[230])
        self.assertLess(true_plob[230], true_plob[100])
        script = load_source("C9-SANDBOX-003-ENTANGLEMENT-FIXED.py")
        if script is not None:
            self.assertIn('"plob_crossover": True', script)

    def test_latency_seeded_reproduces_readme(self):
        # Script: np.random.seed(42) at import, no draws before the
        # latency test, jitter sigma = 10% of one-way latency.
        one_way_s = 420.0 / C_FIBER
        rng = np.random.RandomState(42)
        latencies_ms = (one_way_s + rng.normal(0, 0.1 * one_way_s,
                                               1000)) * 1000
        mean_ms, max_ms = float(latencies_ms.mean()), \
            float(latencies_ms.max())
        rtt_ms = 2 * one_way_s * 1000
        # README: mean 2.09 ms, max 2.90 ms, RTT 4.18 ms, stable.
        self.assertAlmostEqual(mean_ms, 2.0949884318129386, places=12)
        self.assertAlmostEqual(max_ms, 2.896531631074937, places=12)
        self.assertAlmostEqual(rtt_ms, 4.181892405882529, places=12)
        self.assertEqual((round(mean_ms, 2), round(max_ms, 2),
                          round(rtt_ms, 2)), (2.09, 2.90, 4.18))
        # FIXED stability criterion: max < 5 ms and mean < 3 ms.
        self.assertTrue(max_ms < 5.0 and mean_ms < 3.0)


# ---------------------------------------------------------------- 004

G = 4 * math.pi ** 2  # AU^3 / (Msun yr^2)
AU_TO_RSUN = 215.032
AGE_YR = 580e6
# (name, mass, companion mass, inner semi-major axis AU)
STARS = [("A1", 2.40, 2.20, 0.05), ("A2", 2.20, 2.40, 0.05),
         ("B1", 2.30, 1.30, 0.035), ("B2", 1.30, 2.30, 0.035)]
MASSES = [2.40, 2.20, 2.30, 1.30]
# Fill factors from the script's own Roche formula (see FLAG below).
SCRIPT_FILL = {"A1": 0.4938092849500872, "A2": 0.4617806276430618,
               "B1": 0.674801121879567, "B2": 0.43464584601052986}
# Min pair distances (AU) in the WHFast result JSON, pair order
# A1A2, A1B1, A1B2, A2B1, A2B2, B1B2.
WHFAST_MIN_PAIR_AU = [0.049800301165246134, 0.42854496041400003,
                      0.43472074379129944, 0.4238532973507933,
                      0.4132154796324801, 0.03490587604170818]


def roche_script(q, a):
    """The script's roche_lobe_radius(), verbatim."""
    q13 = q ** (1.0 / 3.0)
    return a * 0.49 * q13 / (0.6 * q13 + math.log(1.0 + q ** 0.5))


def roche_eggleton(q, a):
    """Standard Eggleton (1983): q = M_star / M_companion."""
    q13 = q ** (1.0 / 3.0)
    return a * 0.49 * q13 / (0.6 * q13 ** 2 + math.log(1.0 + q13))


def stellar_radius(mass, age_yr=AGE_YR):
    r_ms = mass ** 0.8
    ms_life = 1e10 / mass ** 2.5
    if age_yr > 0.8 * ms_life:
        expansion = 1.0 + 0.5 * ((age_yr - 0.8 * ms_life)
                                 / (0.2 * ms_life))
        return r_ms * min(expansion, 5.0)
    return r_ms


def kepler_period_days(a_au, total_mass):
    return math.sqrt(a_au ** 3 / total_mass) * 365.25


def quadruple_initial_conditions():
    """The script's setup_system(), planar (all z = 0)."""
    def binary(m1, m2, a):
        v = math.sqrt(G * (m1 + m2) / a)
        return ((a * m2 / (m1 + m2), 0.0), (-a * m1 / (m1 + m2), 0.0),
                (0.0, v * m2 / (m1 + m2)), (0.0, -v * m1 / (m1 + m2)))

    p_a1, p_a2, v_a1, v_a2 = binary(2.40, 2.20, 0.05)
    p_b1, p_b2, v_b1, v_b2 = binary(2.30, 1.30, 0.035)
    a_ab, e_ab = 1.2, 0.62
    r_peri = a_ab * (1 - e_ab)  # start at outer periastron
    v_peri = math.sqrt(G * sum(MASSES) * (1 + e_ab)
                       / (a_ab * (1 - e_ab)))
    off_a = -r_peri * 3.6 / 8.2
    off_b = r_peri * 4.6 / 8.2
    voff_a = v_peri * 3.6 / 8.2
    voff_b = -v_peri * 4.6 / 8.2
    pos = [(p_a1[0] + off_a, 0.0), (p_a2[0] + off_a, 0.0),
           (p_b1[0] + off_b, 0.0), (p_b2[0] + off_b, 0.0)]
    vel = [(0.0, v_a1[1] + voff_a), (0.0, v_a2[1] + voff_a),
           (0.0, v_b1[1] + voff_b), (0.0, v_b2[1] + voff_b)]
    return pos, vel


def integrate_rk4(pos, vel, dt, n_steps):
    """Script's RK4 scheme in pure Python; tracks pair-distance
    extrema and max barycentric distance.  Returns (mins, maxs,
    max_r, final_pos, final_vel)."""
    pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]

    def acc(p):
        a = [[0.0, 0.0] for _ in range(4)]
        for i in range(4):
            for j in range(4):
                if i == j:
                    continue
                dx, dy = p[j][0] - p[i][0], p[j][1] - p[i][1]
                d2 = dx * dx + dy * dy
                s = G * MASSES[j] / (d2 * math.sqrt(d2))
                a[i][0] += s * dx
                a[i][1] += s * dy
        return a

    def shifted(p, k, f):
        return [(p[i][0] + f * k[i][0], p[i][1] + f * k[i][1])
                for i in range(4)]

    mins, maxs, max_r = [math.inf] * 6, [0.0] * 6, 0.0
    p, v = list(pos), list(vel)
    for _ in range(n_steps):
        k1v = [(a[0] * dt, a[1] * dt) for a in acc(p)]
        k1r = [(x[0] * dt, x[1] * dt) for x in v]
        k2v = [(a[0] * dt, a[1] * dt) for a in acc(shifted(p, k1r, 0.5))]
        k2r = [((v[i][0] + 0.5 * k1v[i][0]) * dt,
                (v[i][1] + 0.5 * k1v[i][1]) * dt) for i in range(4)]
        k3v = [(a[0] * dt, a[1] * dt) for a in acc(shifted(p, k2r, 0.5))]
        k3r = [((v[i][0] + 0.5 * k2v[i][0]) * dt,
                (v[i][1] + 0.5 * k2v[i][1]) * dt) for i in range(4)]
        k4v = [(a[0] * dt, a[1] * dt) for a in acc(shifted(p, k3r, 1.0))]
        k4r = [((v[i][0] + k3v[i][0]) * dt,
                (v[i][1] + k3v[i][1]) * dt) for i in range(4)]
        v = [(v[i][0] + (k1v[i][0] + 2 * k2v[i][0] + 2 * k3v[i][0]
                         + k4v[i][0]) / 6,
              v[i][1] + (k1v[i][1] + 2 * k2v[i][1] + 2 * k3v[i][1]
                         + k4v[i][1]) / 6) for i in range(4)]
        p = [(p[i][0] + (k1r[i][0] + 2 * k2r[i][0] + 2 * k3r[i][0]
                         + k4r[i][0]) / 6,
              p[i][1] + (k1r[i][1] + 2 * k2r[i][1] + 2 * k3r[i][1]
                         + k4r[i][1]) / 6) for i in range(4)]
        for idx, (i, j) in enumerate(pairs):
            d = math.hypot(p[j][0] - p[i][0], p[j][1] - p[i][1])
            mins[idx] = min(mins[idx], d)
            maxs[idx] = max(maxs[idx], d)
        max_r = max(max_r, max(math.hypot(*x) for x in p))
    return mins, maxs, max_r, p, v


class TestQuadruple004(unittest.TestCase):
    def test_roche_fill_factors_script_formula(self):
        fills = {}
        for name, m1, m2, a in STARS:
            # Script passes q = companion/star into its formula.
            rl_rsun = roche_script(m2 / m1, a) * AU_TO_RSUN
            fills[name] = stellar_radius(m1) / rl_rsun
            self.assertAlmostEqual(fills[name], SCRIPT_FILL[name],
                                   places=12, msg=name)
            self.assertLess(fills[name], 0.9, msg=name)  # "STABLE"
        # README: "all four stars stable, max fill factor 0.67".
        self.assertEqual(max(fills, key=fills.get), "B1")
        self.assertEqual(round(max(fills.values()), 2), 0.67)

    def test_roche_formula_is_not_standard_eggleton(self):
        # FLAG: the script's denominator 0.6*q^(1/3) + ln(1+sqrt(q))
        # is not Eggleton's 0.6*q^(2/3) + ln(1+q^(1/3)), and it is fed
        # q = M_companion/M_star where Eggleton takes the inverse.
        # With the standard formula the max fill (still B1, still
        # stable) is 0.729, not 0.675.  The stability conclusion
        # survives; the quoted 0.67 does not.
        fills = {name: stellar_radius(m1)
                 / (roche_eggleton(m1 / m2, a) * AU_TO_RSUN)
                 for name, m1, m2, a in STARS}
        self.assertAlmostEqual(fills["B1"], 0.7292082597264119, places=12)
        self.assertLess(max(fills.values()), 0.9)
        self.assertGreater(max(fills.values()),
                           max(SCRIPT_FILL.values()) + 0.05)

    def test_classifier_hierarchical_2p2(self):
        period_ratio = 224.5 / min(2.0, 1.4)
        hierarchy = min(period_ratio / 100.0, 1.0)
        self.assertAlmostEqual(period_ratio, 160.35714285714286, places=12)
        self.assertEqual(hierarchy, 1.0)
        self.assertTrue(hierarchy > 0.5 and 0.62 > 0.3)
        result = load_source("C9-2026-ASTRO-030_sandbox_result.json")
        if result is not None:
            self.assertEqual(result["overall"], "PASS")
            clf = result["ac_classifier"]
            self.assertEqual(clf["classification"], "HIERARCHICAL_2P2")
            self.assertAlmostEqual(clf["features"]["period_ratio"],
                                   period_ratio, places=12)
            # README WHFast claims, as recorded (not re-run here):
            # no ejections/mergers, inner binaries 0.035-0.050 AU,
            # AB periastron passages >= 0.41 AU.
            stab = result["nbody_stability"]
            self.assertFalse(stab["ejections"])
            self.assertFalse(stab["mergers"])
            self.assertEqual(stab["min_pair_distances_AU"],
                             WHFAST_MIN_PAIR_AU)
            self.assertAlmostEqual(min(WHFAST_MIN_PAIR_AU[0],
                                       WHFAST_MIN_PAIR_AU[5]),
                                   0.03490587604170818, places=15)
            self.assertGreaterEqual(min(WHFAST_MIN_PAIR_AU[1:5]), 0.41)

    def test_stated_periods_inconsistent_with_semi_major_axes(self):
        # FLAG: the classifier uses stated periods (2.0, 1.4,
        # 224.5 d) while the n-body setup uses stated semi-major
        # axes (0.05, 0.035, 1.2 AU) and masses; Kepler's third law
        # says those describe different orbits, most sharply for the
        # outer pair (167.7 d, not 224.5 d -- a 224.5 d outer orbit
        # at 8.2 Msun would need a ~= 1.66 AU).  Each half of the
        # script is internally consistent; they are not the same
        # system.  Assert the true Kepler periods.
        self.assertAlmostEqual(kepler_period_days(0.05, 4.6),
                               1.9039972433586643, places=12)
        self.assertAlmostEqual(kepler_period_days(0.035, 3.6),
                               1.260494748786662, places=12)
        self.assertAlmostEqual(kepler_period_days(1.2, 8.2),
                               167.6699240013967, places=10)
        self.assertLess(kepler_period_days(1.2, 8.2), 224.5 * 0.8)

    def test_reduced_nbody_two_years_bound_and_noncolliding(self):
        # Reduced-scale stand-in for the 10,000-year claim: same
        # initial conditions, RK4, dt = 5e-5 yr (~25 steps per
        # shortest inner orbit), 2 years (~4.4 outer orbits).
        pos, vel = quadruple_initial_conditions()
        # Barycentre at rest at the origin, as constructed.
        for axis in range(2):
            self.assertAlmostEqual(
                sum(MASSES[i] * pos[i][axis] for i in range(4)), 0.0,
                places=12)
            self.assertAlmostEqual(
                sum(MASSES[i] * vel[i][axis] for i in range(4)), 0.0,
                places=9)
        mins, maxs, max_r, _p, _v = integrate_rk4(
            pos, vel, dt=5e-5, n_steps=40000)
        # No ejection (script threshold: > 10 AU) and no merger
        # (script threshold: pair distance < 0.001 AU).
        self.assertLess(max_r, 2.0)
        self.assertGreater(min(mins), 0.001)
        # Inner binaries hold near their semi-major axes, matching
        # the WHFast JSON's inner minima (0.0498 / 0.0349 AU).
        self.assertGreater(mins[0], 0.045)   # A1-A2
        self.assertLess(maxs[0], 0.055)
        self.assertGreater(mins[5], 0.030)   # B1-B2
        self.assertLess(maxs[5], 0.040)
        # Cross-binary (AB) closest approaches stay >= ~0.41 AU,
        # as in the README/WHFast record (min 0.413 AU there).
        self.assertGreaterEqual(min(mins[1:5]), 0.40)
        self.assertLess(min(mins[1:5]), 0.43)

    def test_script_fallback_timestep_and_hardcoded_stability(self):
        # FLAG: the script's pure-Python RK4 fallback uses
        # dt = 0.01 yr = 3.65 d, longer than either inner period
        # (Kepler: 1.90 d and 1.26 d), so it cannot resolve the
        # inner binaries it is meant to test.  Its REBOUND path
        # keeps only the final snapshot, and check_stability()
        # returns "a_stability": True unconditionally.  The PASS in
        # the repo rests on the external WHFast run, not on either
        # path in the uploaded script.
        self.assertGreater(0.01 * 365.25, kepler_period_days(0.05, 4.6))
        self.assertGreater(0.01 * 365.25, kepler_period_days(0.035, 3.6))
        script = load_source("C9-SANDBOX-004-QUADRUPLE-v2.py")
        if script is not None:
            self.assertIn('"a_stability": True', script)
            self.assertIn("traj = np.array([final_pos])", script)


# --------------------------------------------------------------- runner

RUNNER_TESTS = {
    "001": ("C9-SANDBOX-001-GLUEBALL.py", "C9-2026-QCD-001"),
    "002": ("C9-SANDBOX-002-KONDO.py", "C9-2026-MATSCI-002"),
    "003": ("C9-SANDBOX-003-ENTANGLEMENT.py", "C9-2026-QINFO-009"),
    "004": ("C9-SANDBOX-004-QUADRUPLE.py", "C9-2026-ASTRO-030"),
    "005": ("C9-SANDBOX-005-DNA.py", "C9-2026-BIO-027"),
}
# Script filenames actually uploaded under research/sandbox/.
UPLOADED_SCRIPTS = {
    "C9-SANDBOX-002-KONDO.py", "C9-SANDBOX-002-KONDO-v2.py",
    "C9-SANDBOX-003-ENTANGLEMENT-FIXED.py",
    "C9-SANDBOX-004-QUADRUPLE-v2.py", "C9-SANDBOX-RUNNER-ALL.py",
}


class TestRunnerAll(unittest.TestCase):
    def test_only_v1_kondo_matches_canonical_names_as_uploaded(self):
        # README notes the canonical-name mismatch.  Its sharper
        # consequence: as uploaded, the runner finds exactly one of
        # five scripts -- the v1 Kondo script, whose recorded result
        # is FAIL -- and skips 001/003/004/005 (003/004 exist only
        # under -FIXED/-v2 names, 001/005 are absent by design).
        found = {tid: script for tid, (script, _eid)
                 in RUNNER_TESTS.items() if script in UPLOADED_SCRIPTS}
        self.assertEqual(found, {"002": "C9-SANDBOX-002-KONDO.py"})
        # Runner bookkeeping: skipped tests return None and are not
        # counted as pass or fail, but pass_rate divides by all
        # requested tests.  A full as-uploaded run therefore reports
        # at best n_pass=0, n_fail=1, pass_rate=0/5 -- the suite
        # PASSes in the README come from the renamed/verified
        # variants, not from running the runner on the repo layout.
        results = [{"overall": "FAIL"}]  # the one script it can run
        n_pass = sum(r["overall"] == "PASS" for r in results)
        n_fail = sum(r["overall"] == "FAIL" for r in results)
        self.assertEqual((n_pass, n_fail, n_pass / len(RUNNER_TESTS)),
                         (0, 1, 0.0))

    def test_runner_output_filenames(self):
        # FLAG (minor): README says the runner "aggregates results
        # to C9_SANDBOX_AGGREG.json" and appends a
        # "c9_bus.jsonl-compatible entry"; the script actually
        # writes C9_SANDBOX_AGGREGATE.json and defaults the bus
        # output to c9_sandbox_results.jsonl.  Also, run_test()
        # loads <entry>_sandbox_result.json after the subprocess
        # without checking its exit code, so a stale result file
        # from an earlier run would be reported as this run's
        # result; and its 120 s timeout is far below the quadruple
        # script's own IAS15/RK4 runtime.
        script = load_source("C9-SANDBOX-RUNNER-ALL.py")
        if script is None:
            self.skipTest("fetched runner script not present")
        self.assertIn("C9_SANDBOX_AGGREGATE.json", script)
        self.assertNotIn("C9_SANDBOX_AGGREG.json", script)
        self.assertIn("c9_sandbox_results.jsonl", script)
        self.assertIn("timeout=120", script)
        readme = load_source("README.md")
        if readme is not None:
            self.assertIn("C9_SANDBOX_AGGREG.json", readme)


if __name__ == "__main__":
    unittest.main()
