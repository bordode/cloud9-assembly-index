"""Worked experiment for research/superres-debinning/README.md.

What this computes
------------------
Reimplements, from the README/script text, the synthetic super-resolution
debinning replication: 72x72 seeded scenes (`nebula` = 1/k^1.5-filtered
noise, `stars` = 25 Gaussians of FWHM 1.3 px, `mixed`), block-mean binning
by b in {2, 3, 4}, sensor noise sigma (binned noise sigma/b), and
reconstruction by minimising (1/K) sum_k ||y_k - A_k x||^2 + lam ||Lap x||^2
(periodic Laplacian) over the 13-point half-decade lambda grid 1e-6..1,
solved by conjugate gradients.  It checks the README's three experiments:

  E1  blind-lambda criteria (residual whiteness, L-curve corner, GCV with
      2 Hutchinson probes) vs the oracle lambda, single frame: whiteness
      over-regularises smooth scenes (~30-35% RMSE cost), GCV is fine on
      smooth scenes (~2%) but fails on stars at low noise (~11%), and the
      L-curve fails on stars at sigma=0.05 (~14%); RMSE basins are flat
      (mean ~3.8 decades within 2% of optimum).
  E2  dithering at b=3 (all 9 integer fine-pixel phases): oracle RMSE
      single 0.0373 > noise-matched stack 0.0324 > full stack 0.0247, and
      whiteness/GCV blind costs collapse under dithering even at matched
      total noise while the L-curve does not improve.
  E3  vanishing point vs bilinear upsampling: stars crosses zero gain at
      sigma*b ~ 0.052-0.066 (not the thread's universal 0.075), while the
      smooth scenes never cross by sigma=0.08.

Scaling: identical scenes, seeding scheme, grid and solver tolerance as
`superres_study.py`, but 1 noise seed instead of 5 (E1/E2) / 4 (E3), so
pooled means are checked to a few percentage points (the README itself
says "treat percentages as +/- a few points") and worst-case cells only
qualitatively.  Two solver details differ without changing the objective:
GCV probe solves are warm-started across lambda, and for the full-phase
dithered stack the averaged normal operator (circulant under periodic
boundaries) is applied through its Fourier spectrum instead of summing
9 bin/bin-transpose pairs per CG step; a test below verifies the two
forms agree to 1e-12 and that the spectrum has the box-filter nulls the
README describes (the stacked operator stays rank-deficient).

What this does NOT show
-----------------------
Anything about real Hubble images or the original thread's data: scenes
are synthetic, boundaries periodic, and numbers are not comparable to the
thread's (different scenes and lambda normalisation, as the README says).
It does not retest the claim that the pixel-integrated data term is the
main win (the README marks that "not retested here"), nor the separate
sub-pixel-phase / Hubble-crop pipeline behind RESULTS-passes-a-b.md,
whose numbers come from code that is not in this folder; only its
qualitative Part B direction (dithering collapses blind-lambda cost,
GCV most, L-curve least) is mirrored by E2 here.  A blind criterion
landing near the oracle on these scenes does not make it reliable in
general -- E1's point is precisely that reliability is scene-dependent.
"""

import unittest

import numpy as np
from scipy.ndimage import zoom
from scipy.sparse.linalg import LinearOperator, cg

N = 72
LAMS = np.logspace(-6, 0, 13)
SCENES = ["nebula", "stars", "mixed"]
CRITERIA = ["whiteness", "lcurve", "gcv"]
SIGS_E3 = [0, 0.005, 0.01, 0.02, 0.03, 0.04, 0.06, 0.08]

# ---------------------------------------------------------------- scenes
def _norm(x):
    x = x - x.min()
    return x / x.max()


def _nebula(rng):
    f = np.fft.fftfreq(N)
    k = np.hypot(*np.meshgrid(f, f))
    k[0, 0] = 1
    return _norm(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * k ** -1.5).real)


def _stars(rng, n=25, fwhm=1.3):
    yy, xx = np.mgrid[:N, :N]
    s = fwhm / 2.355
    img = np.zeros((N, N))
    for _ in range(n):
        cy, cx = rng.uniform(0, N, 2)
        fl = rng.lognormal(0, 0.8)
        img += fl * np.exp(-((yy - cy) ** 2 + (xx - cx) ** 2) / (2 * s * s))
    return img


def scene(name):
    rng = np.random.default_rng(100 + SCENES.index(name))
    if name == "nebula":
        return _nebula(rng)
    if name == "stars":
        return _norm(_stars(rng) + 0.02)
    return _norm(0.7 * _nebula(rng) + 0.3 * _norm(_stars(rng)))


# -------------------------------------------------------------- operators
def bin_(x, b, s=(0, 0)):
    """Block-mean binning, optionally after an integer-pixel roll."""
    if s != (0, 0):
        x = np.roll(x, s, axis=(0, 1))
    return x.reshape(N // b, b, N // b, b).mean((1, 3))


def binT(z, b, s=(0, 0)):
    """Adjoint of bin_."""
    u = np.repeat(np.repeat(z, b, 0), b, 1) / b ** 2
    if s != (0, 0):
        u = np.roll(u, (-s[0], -s[1]), axis=(0, 1))
    return u


def lap(x):
    return (4 * x - np.roll(x, 1, 0) - np.roll(x, -1, 0)
            - np.roll(x, 1, 1) - np.roll(x, -1, 1))


_F = np.fft.fftfreq(N)
_LAP_EIG = 4 - 2 * np.cos(2 * np.pi * _F)[:, None] - 2 * np.cos(2 * np.pi * _F)[None, :]
_DITHER_SPECTRUM = {}


def dither_spectrum(b):
    """Fourier spectrum of (1/K) sum_s A_s^T A_s over all b*b phases.

    Computed from the operator's delta response; periodic boundaries make
    the averaged operator circulant, so this is exact, not an approximation.
    """
    if b not in _DITHER_SPECTRUM:
        shifts = [(i, j) for i in range(b) for j in range(b)]
        delta = np.zeros((N, N))
        delta[0, 0] = 1.0
        resp = sum(binT(bin_(delta, b, s), b, s) for s in shifts) / len(shifts)
        _DITHER_SPECTRUM[b] = np.fft.fft2(resp).real
    return _DITHER_SPECTRUM[b]


def _cg(M, rhs, x0=None):
    # atol='legacy' pins the stopping rule the study ran under, across
    # scipy versions that renamed tol -> rtol and changed the atol default.
    try:
        x, _ = cg(M, rhs, x0=x0, rtol=1e-6, atol="legacy", maxiter=600)
    except TypeError:  # scipy < 1.12 spells it tol
        x, _ = cg(M, rhs, x0=x0, tol=1e-6, atol="legacy", maxiter=600)
    except ValueError:  # future scipy without the legacy mode
        x, _ = cg(M, rhs, x0=x0, rtol=1e-6, atol=0.0, maxiter=600)
    return x


def white(res):
    sc = 0.0
    for r in res:
        r = r - r.mean()
        v = (r * r).mean() + 1e-30
        for d in ((0, 1), (1, 0), (1, 1), (1, -1)):
            c = (r * np.roll(r, d, (0, 1))).mean() / v
            sc += c * c
    return sc / len(res)


def lcurve_pick(rn, pen):
    t = np.log(LAMS)
    x, y = np.log(rn), np.log(pen + 1e-12)
    x1, y1 = np.gradient(x, t), np.gradient(y, t)
    x2, y2 = np.gradient(x1, t), np.gradient(y1, t)
    k = (x1 * y2 - y1 * x2) / (x1 ** 2 + y1 ** 2 + 1e-30) ** 1.5
    k[0] = k[-1] = -np.inf
    return int(np.argmax(k))


def sweep(x, b, shifts, ys, crit=True, probes=2, seed=0):
    """Fit over the lambda grid; objective (1/K) sum||y_k-A_k x||^2 + lam||Lap x||^2."""
    K, m = len(shifts), N // b
    rhs = sum(binT(y, b, s) for y, s in zip(ys, shifts)) / K
    full_phase = K == b * b and K > 1
    spec = dither_spectrum(b) if full_phase else None

    def mk(lam):
        def mv(v):
            X = v.reshape(N, N)
            if full_phase:
                denom = spec + lam * _LAP_EIG ** 2 + 1e-10
                return np.fft.ifft2(np.fft.fft2(X) * denom).real.ravel()
            out = (sum(binT(bin_(X, b, s), b, s) for s in shifts) / K
                   + lam * lap(lap(X)) + 1e-10 * X)
            return out.ravel()
        return LinearOperator((N * N, N * N), matvec=mv, dtype=float)

    rng = np.random.default_rng(seed)
    Z = [[rng.choice([-1.0, 1.0], (m, m)) for _ in shifts]
         for _ in range(probes)] if crit else []
    W = [sum(binT(zk, b, s) for zk, s in zip(z, shifts)) for z in Z]
    rm, wh, gc, rn, pen = [], [], [], [], []
    x0, u0 = None, [None] * probes
    for lam in LAMS:
        M = mk(lam)
        xh = _cg(M, rhs.ravel(), x0).reshape(N, N)
        x0 = xh.ravel()
        rm.append(np.sqrt(np.mean((xh - x) ** 2)))
        if not crit:
            continue
        res = [y - bin_(xh, b, s) for y, s in zip(ys, shifts)]
        r2 = sum((r ** 2).sum() for r in res)
        rn.append(np.sqrt(r2 / (K * m * m)))
        pen.append(np.linalg.norm(lap(xh)))
        wh.append(white(res))
        tr = 0.0
        for i, z in enumerate(Z):
            u = _cg(M, W[i].ravel(), u0[i]).reshape(N, N)
            u0[i] = u.ravel()
            tr += sum((zk * bin_(u, b, s)).sum() for zk, s in zip(z, shifts)) / K
        tr /= probes
        mt = K * m * m
        gc.append(mt * r2 / (mt - tr) ** 2)
    rm = np.array(rm)
    if not crit:
        return dict(rmse=rm)
    picks = dict(whiteness=int(np.argmin(wh)),
                 lcurve=lcurve_pick(np.array(rn), np.array(pen)),
                 gcv=int(np.argmin(gc)))
    o = int(np.argmin(rm))
    return dict(rmse=rm, oracle=o, picks=picks,
                cost={k: float(rm[v] / rm[o] - 1) for k, v in picks.items()},
                basin_decades=float(0.5 * np.sum(rm <= 1.02 * rm[o])))


def rng_for(*a):
    return np.random.default_rng([int(v) for v in a])


def pool_mean(cells, pred=lambda c: True):
    """Mean blind-lambda cost (%) per criterion over the selected cells."""
    sel = [c for c in cells if pred(c)]
    return {k: 100 * float(np.mean([c["cost"][k] for c in sel])) for k in CRITERIA}


# ------------------------------------------------------------- experiments
def run_e1(seed=0):
    cells = []
    for si, sc in enumerate(SCENES):
        x = scene(sc)
        for b in (2, 3, 4):
            for sg in (0.02, 0.05):
                rng = rng_for(1, si, b, sg * 1e4, seed)
                ys = [bin_(x, b) + sg / b * rng.standard_normal((N // b, N // b))]
                r = sweep(x, b, [(0, 0)], ys, seed=seed)
                cells.append(dict(scene=sc, b=b, sigma=sg, **r))
    return cells


def run_e2(seed=0):
    cells, b = [], 3
    sh = [(i, j) for i in range(b) for j in range(b)]
    K = len(sh)
    for si, sc in enumerate(SCENES):
        x = scene(sc)
        for sg in (0.02, 0.05):
            for mode in ("single", "dither_full", "dither_matched"):
                rng = rng_for(2, si, b, sg * 1e4, seed)
                if mode == "single":
                    S, f = [(0, 0)], 1.0
                else:
                    S, f = sh, (1.0 if mode == "dither_full" else np.sqrt(K))
                ys = [bin_(x, b, s) + f * sg / b * rng.standard_normal((N // b, N // b))
                      for s in S]
                r = sweep(x, b, S, ys, seed=seed)
                cells.append(dict(scene=sc, sigma=sg, mode=mode,
                                  oracle_rmse=float(r["rmse"][r["oracle"]]), **r))
    return cells


def run_e3(seed=0):
    cells = []
    for si, sc in enumerate(SCENES):
        x = scene(sc)
        for b in (2, 3, 4):
            gains = []
            for sg in SIGS_E3:
                rng = rng_for(3, si, b, sg * 1e4, seed)
                y = bin_(x, b) + sg / b * rng.standard_normal((N // b, N // b))
                bil = zoom(y, b, order=1, grid_mode=True, mode="grid-wrap")
                rb = np.sqrt(np.mean((bil - x) ** 2))
                rf = sweep(x, b, [(0, 0)], [y], crit=False)["rmse"].min()
                gains.append(float((rb - rf) / rb))
            cross = None
            for i in range(1, len(SIGS_E3)):
                if gains[i - 1] > 0 >= gains[i]:
                    cross = (SIGS_E3[i - 1] + (SIGS_E3[i] - SIGS_E3[i - 1])
                             * gains[i - 1] / (gains[i - 1] - gains[i]))
                    break
            cells.append(dict(scene=sc, b=b, gain=gains, sigma_star=cross))
    return cells


class TestSuperresDebinningReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e1 = run_e1()
        cls.e2 = run_e2()
        cls.e3 = run_e3()

    # -- operator sanity -------------------------------------------------
    def test_bin_adjoint_and_constants(self):
        rng = np.random.default_rng(0)
        x, z = rng.standard_normal((N, N)), rng.standard_normal((N // 3, N // 3))
        for s in [(0, 0), (1, 2)]:
            self.assertAlmostEqual(float((bin_(x, 3, s) * z).sum()),
                                   float((x * binT(z, 3, s)).sum()), places=10)
        self.assertTrue(np.allclose(bin_(np.ones((N, N)), 4), 1.0))
        self.assertTrue(np.allclose(lap(np.ones((N, N))), 0.0))
        for name in SCENES:  # seeded scenes are normalised to [0, 1]
            img = scene(name)
            self.assertAlmostEqual(float(img.min()), 0.0, places=12)
            self.assertAlmostEqual(float(img.max()), 1.0, places=12)

    def test_dithered_operator_is_circulant_and_rank_deficient(self):
        # README: full-phase stacking is still rank-deficient (box-filter
        # nulls at k/b cycles/px), so the prior still matters.
        b = 3
        shifts = [(i, j) for i in range(b) for j in range(b)]
        rng = np.random.default_rng(1)
        x = rng.standard_normal((N, N))
        direct = sum(binT(bin_(x, b, s), b, s) for s in shifts) / len(shifts)
        via_fft = np.fft.ifft2(np.fft.fft2(x) * dither_spectrum(b)).real
        self.assertLess(float(np.abs(direct - via_fft).max()), 1e-12)
        spec = dither_spectrum(b)
        self.assertLess(float(spec.min()), 1e-12)          # exact nulls exist
        self.assertGreater(float((spec < 1e-9).mean()), 0.05)
        self.assertAlmostEqual(float(spec.max()), 1.0 / b ** 2, places=12)

    # -- E1: blind lambda, single frame ----------------------------------
    def test_e1_blind_lambda_costs_match_readme_table(self):
        # README E1 mean costs (%) over b and 5 seeds; here 1 seed, so a
        # few-percentage-point tolerance (observed deviation <= 1.6 pp).
        expected = {
            ("nebula", 0.02): dict(whiteness=35.0, lcurve=0.2, gcv=2.1),
            ("nebula", 0.05): dict(whiteness=30.2, lcurve=2.3, gcv=1.8),
            ("stars", 0.02): dict(whiteness=10.8, lcurve=1.4, gcv=10.8),
            ("stars", 0.05): dict(whiteness=1.0, lcurve=14.4, gcv=1.0),
            ("mixed", 0.02): dict(whiteness=34.4, lcurve=0.3, gcv=2.9),
            ("mixed", 0.05): dict(whiteness=28.0, lcurve=2.8, gcv=1.9),
        }
        for (sc, sg), exp in expected.items():
            got = pool_mean(self.e1, lambda c: c["scene"] == sc and c["sigma"] == sg)
            for k in CRITERIA:
                self.assertAlmostEqual(got[k], exp[k], delta=5.0,
                                       msg=f"E1 {sc} sigma={sg} {k}: {got[k]:.1f}% "
                                           f"vs README {exp[k]}%")

    def test_e1_scene_dependence_and_flat_basins(self):
        smooth = [c for c in self.e1 if c["scene"] in ("nebula", "mixed")]
        # Whiteness over-regularises smooth scenes: it picks lambda at or
        # above the oracle and pays >25% mean RMSE for it.
        self.assertTrue(all(c["picks"]["whiteness"] >= c["oracle"] for c in smooth))
        self.assertGreater(np.mean([c["cost"]["whiteness"] for c in smooth]), 0.25)
        # GCV is fine on smooth scenes but fails on stars at low noise.
        self.assertLess(np.mean([c["cost"]["gcv"] for c in smooth]), 0.05)
        stars_low = pool_mean(self.e1, lambda c: c["scene"] == "stars" and c["sigma"] == 0.02)
        self.assertGreater(stars_low["gcv"], 8.0)  # percent
        # Wrong-way L-curve corner: stars at sigma=0.05.
        stars_high = pool_mean(self.e1, lambda c: c["scene"] == "stars" and c["sigma"] == 0.05)
        self.assertGreater(stars_high["lcurve"], 10.0)
        self.assertLess(stars_high["gcv"], 5.0)
        # Flat basins: mean width within 2% of optimum ~3.8 decades.
        basin = float(np.mean([c["basin_decades"] for c in self.e1]))
        self.assertAlmostEqual(basin, 3.8, delta=0.6)

    # -- E2: dithering ----------------------------------------------------
    def test_e2_dithering_matches_readme_table(self):
        expected_cost = {  # README E2 mean costs (%); 1 seed here
            "single": dict(whiteness=23.9, lcurve=2.8, gcv=2.7),
            "dither_full": dict(whiteness=3.2, lcurve=6.1, gcv=0.2),
            "dither_matched": dict(whiteness=1.1, lcurve=5.7, gcv=0.2),
        }
        expected_oracle = {"single": 0.0373, "dither_full": 0.0247,
                           "dither_matched": 0.0324}
        oracle = {}
        for mode in expected_cost:
            sel = [c for c in self.e2 if c["mode"] == mode]
            got = pool_mean(sel)
            for k in CRITERIA:
                self.assertAlmostEqual(got[k], expected_cost[mode][k], delta=3.0,
                                       msg=f"E2 {mode} {k}: {got[k]:.1f}% vs "
                                           f"README {expected_cost[mode][k]}%")
            oracle[mode] = float(np.mean([c["oracle_rmse"] for c in sel]))
            self.assertAlmostEqual(oracle[mode], expected_oracle[mode], delta=0.002)
        # Matched-noise stack still beats single frame: conditioning, not
        # just extra data, is doing the work.
        self.assertLess(oracle["dither_full"], oracle["dither_matched"])
        self.assertLess(oracle["dither_matched"], oracle["single"])
        single = pool_mean(self.e2, lambda c: c["mode"] == "single")
        matched = pool_mean(self.e2, lambda c: c["mode"] == "dither_matched")
        self.assertLess(matched["whiteness"], single["whiteness"] / 4)
        self.assertLess(matched["gcv"], 1.0)
        self.assertGreater(matched["lcurve"], single["lcurve"])  # does not improve

    # -- E3: vanishing point ---------------------------------------------
    def test_e3_vanishing_point_not_universal(self):
        by_cell = {(c["scene"], c["b"]): c for c in self.e3}
        # Stars: sigma* x b in 0.052-0.066 per README, below the thread's 0.075.
        for b, exp in [(2, 0.052), (3, 0.053), (4, 0.066)]:
            cross = by_cell[("stars", b)]["sigma_star"]
            self.assertIsNotNone(cross, f"stars b={b} should cross in range")
            self.assertAlmostEqual(cross * b, exp, delta=0.012)
            self.assertLess(cross * b, 0.075)
        # Smooth scenes never cross by sigma=0.08, and still gain there.
        for sc in ("nebula", "mixed"):
            for b in (2, 3, 4):
                cell = by_cell[(sc, b)]
                self.assertIsNone(cell["sigma_star"],
                                  f"{sc} b={b} unexpectedly crosses: {cell['gain']}")
                self.assertGreater(cell["gain"][-1], 0.0)
        # README gains at sigma=0.08 for the b=4 smooth cells: +9.8/+9.1%.
        self.assertAlmostEqual(100 * by_cell[("nebula", 4)]["gain"][-1], 9.8, delta=2.0)
        self.assertAlmostEqual(100 * by_cell[("mixed", 4)]["gain"][-1], 9.1, delta=2.0)


if __name__ == "__main__":
    unittest.main()
