"""Worked experiment for research/fractal-calibration/README.md.

What this computes
------------------
Reimplements, in-test, the notebook's two estimator cores
(correlation-integral dimension over radii 0.02-0.15 of extent,
14 radii; box-counting dimension over box sizes 0.05-0.30,
10 sizes; both after min-subtract / max-span normalisation) and
its nine labeled generators, in the notebook's exact seeded order
(SEED=42, N_POINTS=8000, Soneira-Peebles 4**7=16384), and checks
the stored calibration table cell-for-cell: corr_D, box_D,
slope_drift, subsample corr_std, corr_error and verdict for the
line, Sierpinski triangle, Brownian path, square, Sierpinski
carpet, Menger sponge, Soneira-Peebles, uniform cube and the
clustered-not-fractal control.  Pair counts use scipy's cKDTree
when available (the notebook's own counter) with a chunked-numpy
fallback giving identical counts.  An extra known-dimension set
the notebook omits (Cantor set, D=log2/log3) is run through the
same estimators.  README and notebook are read repo-layout first
(../research/fractal-calibration/... relative to this file, i.e.
tests/ at the repo root) with fallback to the fetched copies
under ../sources/fractal-calibration/ preserving repo-relative
paths.  Notebook cells are read as JSON text; no repo code is
executed (cells are only ast-parsed for the syntax check).

What this does NOT show
-----------------------
Anything about the real cosmic web.  The TNG samples behind the
notebook's Step 2/3 numbers are not in the repo (no .npy/.csv
data files in research/fractal-calibration/, only README.md and
the notebook), need an API key and network, and -- as flagged
below -- the stored outputs contradict each other about which
sample was analysed, so the headline TNG dimension (2.234) and
the README's R = -0.969 spectral claim are unverified here.
The calibration battery itself reproduces exactly; several
interpretive claims built on it do not.
"""

import ast
import json
import math
import re
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_CANDIDATE_ROOTS = [_HERE.parent,
                    _HERE.parent / "sources" / "fractal-calibration"]
README_REL = Path("research") / "fractal-calibration" / "README.md"
NB_REL = (Path("research") / "fractal-calibration"
          / "fractal_calibration.ipynb")

CORR_WINDOW = (0.02, 0.15)
BOX_WINDOW = (0.05, 0.30)
SLOPE_TOL = 0.35
AGREE_TOL = 0.35

# Stored calibration table (notebook cell 10 output), verbatim:
# name -> (N, true_D or None, corr_D, box_D, drift, corr_std,
#          verdict, corr_error or None)
STORED = {
    "Line (D=1)": (8000, 1.000, 0.970, 0.928, -0.034, 0.001,
                   "scale-invariant", -0.030),
    "Sierpinski triangle": (8000, 1.585, 1.578, 1.607, -0.013,
                            0.002, "scale-invariant", -0.007),
    "Brownian path 3D (D=2)": (8000, 2.000, 1.596, 1.594, -0.338,
                               0.005, "scale-invariant", -0.404),
    "Square in 3D (D=2)": (8000, 2.000, 1.946, 1.819, -0.058,
                           0.002, "scale-invariant", -0.054),
    "Sierpinski carpet": (8000, 1.893, 1.829, 1.761, -0.070,
                          0.002, "scale-invariant", -0.064),
    "Menger sponge": (8000, 2.727, 2.627, 2.391, -0.064, 0.007,
                      "scale-invariant", -0.100),
    "Soneira-Peebles (galaxy-like)": (16384, 2.358, 2.185, 2.055,
                                      -0.141, 0.004,
                                      "scale-invariant", -0.173),
    "Uniform cube / Poisson null (D=3)": (
        8000, 3.000, 2.918, 2.551, -0.054, 0.011,
        "scale-dependent / unreliable", -0.082),
    "Clustered, NOT fractal": (8000, None, 1.223, 1.487, -1.701,
                               0.003,
                               "scale-dependent / unreliable", None),
}


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def cell_source(cell):
    return "".join(cell.get("source", []))


def cell_output_text(cell):
    out = []
    for o in cell.get("outputs", []):
        if "text" in o:
            out.append("".join(o["text"]) if isinstance(o["text"], list)
                       else o["text"])
        data = o.get("data", {})
        if "text/plain" in data:
            t = data["text/plain"]
            out.append("".join(t) if isinstance(t, list) else t)
    return "\n".join(out)


# -- estimator cores, reimplemented from notebook cell 8 -------------

def normalize(pts):
    pts = pts - pts.min(axis=0)
    return pts / pts.max()


def corr_integral(pts, radii):
    """(pairs within r, self-pairs excluded) / (n*(n-1))."""
    n = len(pts)
    try:
        from scipy.spatial import cKDTree
        tree = cKDTree(pts)
        counts = tree.count_neighbors(tree, radii)
    except ImportError:  # identical counts, chunked numpy
        counts = np.zeros(len(radii), dtype=np.int64)
        r2 = radii ** 2
        for i in range(0, n, 1000):
            d2 = ((pts[i:i + 1000, None, :] - pts[None, :, :]) ** 2
                  ).sum(axis=2)
            for j, rr in enumerate(r2):
                counts[j] += np.count_nonzero(d2 <= rr)
    return (counts - n) / (n * (n - 1))


def _slope(logx, logy):
    return float(np.polyfit(logx, logy, 1)[0])


def corr_dim(pts, window=CORR_WINDOW, n_r=14):
    pts = normalize(np.asarray(pts, float))
    radii = np.logspace(np.log10(window[0]), np.log10(window[1]), n_r)
    c = corr_integral(pts, radii)
    ok = c > 0
    lr, lc = np.log(radii[ok]), np.log(c[ok])
    half = len(lr) // 2
    return (_slope(lr, lc), _slope(lr[:half], lc[:half]),
            _slope(lr[half:], lc[half:]), radii, c)


def box_dim(pts, window=BOX_WINDOW, n_s=10):
    pts = normalize(np.asarray(pts, float))
    eps = np.logspace(np.log10(window[0]), np.log10(window[1]), n_s)
    counts = np.array([len(np.unique(np.floor(pts / e), axis=0))
                       for e in eps])
    return -_slope(np.log(eps), np.log(counts)), eps, counts


def verdict(d_corr, d_box, drift):
    stable = abs(drift) < SLOPE_TOL
    agree = abs(d_corr - d_box) < AGREE_TOL
    return ("scale-invariant" if (stable and agree)
            else "scale-dependent / unreliable")


# -- labeled generators, reimplemented from notebook cell 6 ----------
# rng is threaded explicitly so the seeded sequence matches the
# notebook's: SEED=42 reset in cell 4, generators built in dict
# order in cell 10, then subsample_std consumes rng row by row.

def _ifs(rng, shifts, ratio, n, dim):
    shifts = np.asarray(shifts, float)
    x = rng.random(dim)
    out = np.empty((n, dim))
    ks = rng.integers(0, len(shifts), n + 50)
    for i, k in enumerate(ks):
        x = ratio * x + shifts[k]
        if i >= 50:
            out[i - 50] = x
    return out


def build_battery():
    rng = np.random.default_rng(42)
    n = 8000

    def line():
        p = np.zeros((n, 3)); p[:, 0] = rng.random(n); return p, 1.0

    def triangle():
        s = [(0, 0), (0.5, 0), (0.25, np.sqrt(3) / 4)]
        return _ifs(rng, s, 0.5, n, 2), np.log(3) / np.log(2)

    def brownian():
        return np.cumsum(rng.normal(size=(n, 3)), axis=0), 2.0

    def square():
        p = np.zeros((n, 3)); p[:, :2] = rng.random((n, 2))
        return p, 2.0

    def carpet():
        s = [(i / 3, j / 3) for i in range(3) for j in range(3)
             if not (i == 1 and j == 1)]
        return _ifs(rng, s, 1 / 3, n, 2) * 1.5, np.log(8) / np.log(3)

    def menger():
        s = [(i / 3, j / 3, k / 3) for i in range(3)
             for j in range(3) for k in range(3)
             if (i == 1) + (j == 1) + (k == 1) < 2]
        return _ifs(rng, s, 1 / 3, n, 3) * 1.5, np.log(20) / np.log(3)

    def soneira_peebles(eta=4, lam=1.8, levels=7):
        pts = np.zeros((1, 3)); r = 1.0
        for _ in range(levels):
            r /= lam
            parents = np.repeat(pts, eta, axis=0)
            d = rng.normal(size=parents.shape)
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            d *= r * rng.random((len(parents), 1)) ** (1 / 3)
            pts = parents + d
        return pts, np.log(eta) / np.log(lam)

    def cube():
        return rng.random((n, 3)), 3.0

    def clustered(n_parents=40, sigma=0.02):
        parents = rng.random((n_parents, 3))
        idx = rng.integers(0, n_parents, n)
        return parents[idx] + rng.normal(scale=sigma, size=(n, 3)), None

    tests = {
        "Line (D=1)": line(),
        "Sierpinski triangle": triangle(),
        "Brownian path 3D (D=2)": brownian(),
        "Square in 3D (D=2)": square(),
        "Sierpinski carpet": carpet(),
        "Menger sponge": menger(),
        "Soneira-Peebles (galaxy-like)": soneira_peebles(),
        "Uniform cube / Poisson null (D=3)": cube(),
        "Clustered, NOT fractal": clustered(),
    }
    rows = {}
    for name, (pts, true_d) in tests.items():
        d_corr, d_lo, d_hi, radii, c = corr_dim(pts)
        d_box, _, _ = box_dim(pts)
        drift = d_hi - d_lo
        est = []
        for _ in range(15):  # subsample_std: frac=0.8, reps=15
            sub = pts[rng.choice(len(pts), int(0.8 * len(pts)),
                                 replace=False)]
            est.append(corr_dim(sub)[0])
        rows[name] = {
            "N": len(pts), "true_D": true_d, "corr_D": d_corr,
            "box_D": d_box, "drift": drift,
            "corr_std": float(np.std(est)),
            "verdict": verdict(d_corr, d_box, drift),
            "radii": radii, "c": c,
        }
    return rows


class TestFractalCalibrationReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.nb = json.loads(load_source(NB_REL))
        cls.cells = cls.nb["cells"]
        cls.nb_src = "\n".join(cell_source(c) for c in cls.cells)
        cls.nb_out = "\n".join(cell_output_text(c) for c in cls.cells)
        cls.rows = build_battery()

    # -- README claims vs notebook -----------------------------------

    def test_readme_discipline_and_contents(self):
        for token in ("Same estimators and same scale windows",
                      "fractions of each dataset's extent",
                      '"scale-invariant" only if it passes pre-set '
                      'criteria',
                      "known label",
                      "Step 1", "Step 2", "Step 3", "Extra",
                      "IllustrisTNG API",
                      "pre-registered 3D volume-grid occupancy test",
                      "Generated October 2026; Colab-sourced"):
            self.assertIn(token, self.readme)
        # Notebook states the criteria the README leaves vague:
        # both estimators agree AND slope stable, tolerances 0.35.
        self.assertIn("both estimators agree AND the slope is stable",
                      self.nb_src)
        for token in ("SEED = 42", "N_POINTS = 8000",
                      "CORR_WINDOW = (0.02, 0.15)",
                      "BOX_WINDOW = (0.05, 0.30)",
                      "SLOPE_TOL = 0.35", "AGREE_TOL = 0.35"):
            self.assertIn(token, self.nb_src)

    def test_readme_r_claim_unverifiable_here(self):
        # FLAG (unverified): R = -0.969 for the TNG100-1 halo
        # spectral analysis appears only in the README; neither
        # 0.969 nor any spectral analysis is in the notebook, and
        # no data file ships in the directory, so nothing here
        # can check it.
        self.assertIn("R = −0.969", self.readme)
        self.assertNotIn("0.969", self.nb_src + self.nb_out)

    def test_security_note(self):
        # README: key via Colab Secrets, no credential values
        # embedded.  In the fetched notebook every api-key header
        # takes a variable, never a string literal, and
        # userdata.get(...) is the retrieval route (11 calls).
        self.assertIn("userdata.get('TNG_KEY')", self.readme)
        self.assertIn("no credential values are embedded", self.readme)
        self.assertEqual(self.nb_src.count("userdata.get"), 11)
        self.assertEqual(
            len(re.findall(r"""["']api-key["']\s*:\s*["'][^"']+["']""",
                           self.nb_src)), 0)
        # FLAG (privacy, not credentials): Colab execution metadata
        # with a userId/displayName is embedded in 21 cells.
        with_user = sum("userId" in json.dumps(c.get("metadata", {}))
                        for c in self.cells)
        self.assertEqual(with_user, 21)

    def test_notebook_schema(self):
        self.assertEqual(self.nb["nbformat"], 4)
        self.assertEqual(len(self.cells), 54)
        self.assertEqual(
            sum(c["cell_type"] == "code" for c in self.cells), 43)
        self.assertEqual(
            sum(c["cell_type"] == "markdown" for c in self.cells), 11)
        empty = [i for i, c in enumerate(self.cells)
                 if c["cell_type"] == "code"
                 and not cell_source(c).strip()]
        self.assertEqual(empty, [21, 33, 34])

    def test_notebook_not_runnable_top_to_bottom(self):
        # FLAG: 4 of 43 code cells do not even parse -- cell 29
        # (unclosed bracket in the unbiased loader), cells 51/52
        # (pasted output text saved as code; cell 52's stored
        # output is its own SyntaxError) and cell 53 (bad indent).
        bad = []
        for i, c in enumerate(self.cells):
            if c["cell_type"] != "code":
                continue
            try:
                ast.parse(cell_source(c))
            except SyntaxError:
                bad.append(i)
        self.assertEqual(bad, [29, 51, 52, 53])
        self.assertIn("SyntaxError", json.dumps(
            self.cells[52].get("outputs", [])))

    # -- calibration battery reproduction ----------------------------

    def test_true_dimensions(self):
        # Similarity dimensions log(k)/log(1/ratio), as labelled.
        self.assertAlmostEqual(math.log(3) / math.log(2), 1.585,
                               places=3)   # triangle, k=3, r=1/2
        self.assertAlmostEqual(math.log(8) / math.log(3), 1.893,
                               places=3)   # carpet, k=8, r=1/3
        self.assertAlmostEqual(math.log(20) / math.log(3), 2.727,
                               places=3)   # Menger, k=20, r=1/3
        self.assertAlmostEqual(math.log(4) / math.log(1.8), 2.358,
                               places=3)   # Soneira-Peebles
        self.assertEqual(4 ** 7, 16384)    # its N, not 8000
        for name, row in self.rows.items():
            stored_true = STORED[name][1]
            if stored_true is None:
                self.assertIsNone(row["true_D"], name)
            else:
                self.assertAlmostEqual(row["true_D"], stored_true,
                                       places=3, msg=name)

    def test_battery_reproduces_stored_table(self):
        # The stored table is in the notebook output, and the
        # seeded reimplementation reproduces every entry to the
        # printed 3 decimals.
        for token in ("0.970", "1.578", "1.596", "1.946", "1.829",
                      "2.627", "2.185", "2.918", "1.223", "-1.701"):
            self.assertIn(token, self.nb_out)
        for name, (n, _t, corr, box, drift, std, verd, err) \
                in STORED.items():
            row = self.rows[name]
            self.assertEqual(row["N"], n, name)
            self.assertAlmostEqual(row["corr_D"], corr, places=3,
                                   msg=name)
            self.assertAlmostEqual(row["box_D"], box, places=3,
                                   msg=name)
            self.assertAlmostEqual(row["drift"], drift, places=3,
                                   msg=name)
            self.assertAlmostEqual(row["corr_std"], std, places=3,
                                   msg=name)
            self.assertEqual(row["verdict"], verd, name)
            if err is not None:
                self.assertAlmostEqual(row["corr_D"] - row["true_D"],
                                       err, places=3, msg=name)

    def test_estimator_bias_pattern(self):
        # corr_D underestimates every labeled set except none:
        # all eight corr_errors are negative, from -0.007
        # (triangle) to -0.404 (Brownian).  box_D is worse at
        # high D: cube -0.449, Menger -0.336, Soneira-Peebles
        # -0.303, Brownian -0.406; only the triangle overshoots.
        for name, row in self.rows.items():
            if row["true_D"] is None:
                continue
            self.assertLess(row["corr_D"], row["true_D"], name)
        box_err = {n: r["box_D"] - r["true_D"]
                   for n, r in self.rows.items()
                   if r["true_D"] is not None}
        self.assertAlmostEqual(box_err["Uniform cube / Poisson "
                                       "null (D=3)"], -0.449, places=3)
        self.assertAlmostEqual(box_err["Menger sponge"], -0.336,
                               places=3)
        self.assertAlmostEqual(box_err["Sierpinski triangle"], 0.022,
                               places=3)
        self.assertEqual(
            [n for n, e in box_err.items() if e > 0],
            ["Sierpinski triangle"])

    def test_brownian_passes_despite_huge_bias(self):
        # FLAG: Brownian path (true D=2) is called
        # "scale-invariant" with corr_D=1.596 -- a -0.404 error,
        # 20% low -- because the criteria only check drift
        # (-0.338, margin 0.012 under the 0.35 tol) and estimator
        # agreement (gap 0.003), never accuracy.  Two estimators
        # agreeing on the same wrong number passes.
        row = self.rows["Brownian path 3D (D=2)"]
        self.assertEqual(row["verdict"], "scale-invariant")
        self.assertAlmostEqual(abs(row["drift"]), 0.338, places=3)
        self.assertAlmostEqual(SLOPE_TOL - abs(row["drift"]), 0.012,
                               places=3)
        self.assertAlmostEqual(abs(row["corr_D"] - row["box_D"]),
                               0.003, places=3)
        self.assertAlmostEqual(row["true_D"] - row["corr_D"], 0.404,
                               places=3)

    def test_uniform_cube_rejected_by_box_bias(self):
        # FLAG: the uniform cube IS scale-invariant (D=3 at every
        # scale; drift -0.054, corr_D 2.918), but the verdict is
        # "scale-dependent / unreliable" solely because box_D
        # saturates at 2.551 over the coarse 0.05-0.30 window,
        # gap 0.366 > 0.35 tol by 0.016.  The notebook reads this
        # as "correctly rejects flat/uniform 3D fills" -- it is
        # estimator bias at the window edge, not detected
        # scale-dependence, and the same bias applies to any
        # real D~3 sample.
        row = self.rows["Uniform cube / Poisson null (D=3)"]
        self.assertAlmostEqual(abs(row["drift"]), 0.054, places=3)
        gap = abs(row["corr_D"] - row["box_D"])
        self.assertAlmostEqual(gap, 0.366, places=3)
        self.assertAlmostEqual(gap - AGREE_TOL, 0.016, places=3)
        self.assertEqual(row["verdict"],
                         "scale-dependent / unreliable")
        self.assertIn("correctly rejects flat/uniform",
                      self.nb_src)

    def test_clustered_control_rejected(self):
        # The key false-positive control works: single-scale
        # Neyman-Scott clusters drift -1.701 (slope collapses
        # across the window), far beyond the 0.35 tol, even
        # though the estimators happen to agree within 0.264.
        row = self.rows["Clustered, NOT fractal"]
        self.assertAlmostEqual(row["drift"], -1.701, places=3)
        self.assertGreater(abs(row["drift"]), 4 * SLOPE_TOL)
        self.assertAlmostEqual(abs(row["corr_D"] - row["box_D"]),
                               0.264, places=3)
        self.assertEqual(row["verdict"],
                         "scale-dependent / unreliable")
        # Its C(r) bends: lower-half slope exceeds upper-half by
        # the full drift, unlike every labeled fractal (<=0.338).
        for name, r in self.rows.items():
            if name != "Clustered, NOT fractal":
                self.assertLess(abs(r["drift"]), 0.35, name)

    def test_verdict_boundaries_are_strict(self):
        self.assertEqual(verdict(2.0, 2.0, 0.349), "scale-invariant")
        self.assertEqual(verdict(2.0, 2.0, 0.35),
                         "scale-dependent / unreliable")
        self.assertEqual(verdict(2.0, 2.349, 0.0), "scale-invariant")
        self.assertEqual(verdict(2.0, 2.35, 0.0),
                         "scale-dependent / unreliable")
        self.assertEqual(verdict(2.0, 2.0, -0.35),
                         "scale-dependent / unreliable")

    def test_scale_windows_under_one_decade(self):
        # "Scale-invariant" is claimed over corr radii spanning
        # 7.5x (0.875 dex) and box sizes 6x (0.778 dex) -- less
        # than one decade each, and the two windows differ, so
        # estimator agreement compares different scale ranges.
        self.assertAlmostEqual(CORR_WINDOW[1] / CORR_WINDOW[0], 7.5,
                               places=9)
        self.assertAlmostEqual(BOX_WINDOW[1] / BOX_WINDOW[0], 6.0,
                               places=9)
        self.assertAlmostEqual(math.log10(7.5), 0.875, places=3)
        self.assertAlmostEqual(math.log10(6.0), 0.778, places=3)
        self.assertNotEqual(CORR_WINDOW, BOX_WINDOW)

    def test_corr_integral_properties(self):
        # C(r) is a pair fraction: monotone, in [0, 1], and the
        # stored curves' radii are the 14 log-spaced window radii.
        for name, row in self.rows.items():
            c = row["c"]
            self.assertTrue(np.all(np.diff(c) >= 0), name)
            self.assertTrue(np.all((c >= 0) & (c <= 1)), name)
            self.assertEqual(len(row["radii"]), 14, name)
            self.assertAlmostEqual(row["radii"][0], 0.02, places=9)
            self.assertAlmostEqual(row["radii"][-1], 0.15, places=9)

    def test_cantor_set_extra_known_dimension(self):
        # Known-dimension set the notebook omits: Cantor set
        # D=log2/log3=0.631.  Same estimators, fresh seed:
        # corr 0.640 (+0.009), box 0.686 (+0.055), drift -0.003
        # -- at low D the bias flips sign vs the battery's
        # uniformly negative corr_errors.
        rng = np.random.default_rng(7)
        x = rng.random()
        out = np.empty(8000)
        for i, k in enumerate(rng.integers(0, 2, 8050)):
            x = x / 3 + (0.0 if k == 0 else 2 / 3)
            if i >= 50:
                out[i - 50] = x
        pts = np.zeros((8000, 3)); pts[:, 0] = out
        d_corr, d_lo, d_hi, _, _ = corr_dim(pts)
        d_box, _, _ = box_dim(pts)
        true_d = math.log(2) / math.log(3)
        self.assertAlmostEqual(true_d, 0.631, places=3)
        self.assertAlmostEqual(d_corr, 0.640, places=3)
        self.assertAlmostEqual(d_box, 0.686, places=3)
        self.assertAlmostEqual(d_hi - d_lo, -0.003, places=3)
        self.assertGreater(d_corr, true_d)
        self.assertEqual(verdict(d_corr, d_box, d_hi - d_lo),
                         "scale-invariant")

    def test_deterministic_grid_line_and_plane(self):
        # Noiseless anchors: points on a line / square grid give
        # box counts scaling as eps^-1 / eps^-2 away from edges.
        t = np.linspace(0, 1, 4001)
        line = np.column_stack([t, np.zeros_like(t),
                                np.zeros_like(t)])
        d_box_line, _, counts = box_dim(line)
        self.assertTrue(np.all(np.diff(counts) <= 0))
        self.assertAlmostEqual(d_box_line, 0.928, delta=0.15)
        g = np.linspace(0, 1, 201)
        xx, yy = np.meshgrid(g, g)
        plane = np.column_stack([xx.ravel(), yy.ravel(),
                                 np.zeros(xx.size)])
        d_corr_plane, _, _, _, _ = corr_dim(plane)
        # Interior pair fraction ~ pi r^2: slope near 2, pulled
        # down by edges exactly as the square row shows (1.946).
        self.assertAlmostEqual(d_corr_plane, 1.946, delta=0.1)

    # -- Step 3 / TNG claims vs stored outputs -----------------------

    def test_bias_claim_in_step3_does_not_reproduce(self):
        # FLAG: Step 3 claims "both estimators have a slight
        # negative bias (underestimating true dimension by
        # roughly 0.1 to 0.2 on structures with D in [2, 3])".
        # The battery's own errors on D in [2,3] rows: corr
        # -0.404, -0.054, -0.100, -0.173, -0.082 and box
        # -0.406, -0.181, -0.336, -0.303, -0.449 -- most
        # lie outside [0.1, 0.2], on both sides.
        self.assertIn("roughly $0.1$ to $0.2$", self.nb_src)
        errs = []
        for name, row in self.rows.items():
            if row["true_D"] is not None and 2 <= row["true_D"] <= 3:
                errs.append(abs(row["corr_D"] - row["true_D"]))
                errs.append(abs(row["box_D"] - row["true_D"]))
        self.assertEqual(len(errs), 10)
        inside = [e for e in errs if 0.1 <= e <= 0.2]
        self.assertLess(len(inside), len(errs) / 2)
        self.assertAlmostEqual(max(errs), 0.449, places=3)
        self.assertAlmostEqual(min(errs), 0.054, places=3)

    def test_bias_correction_arithmetic(self):
        # FLAG: adding the claimed 0.1-0.2 to the TNG corr_D
        # 2.234 gives 2.334-2.434 and to box_D 2.029 gives
        # 2.129-2.229; the stated corrected range "D ~ 2.2-2.4"
        # matches neither estimator's correction.
        self.assertIn("2.2 - 2.4", self.nb_src)
        self.assertAlmostEqual(2.234 + 0.1, 2.334, places=9)
        self.assertAlmostEqual(2.234 + 0.2, 2.434, places=9)
        self.assertAlmostEqual(2.029 + 0.1, 2.129, places=9)
        self.assertAlmostEqual(2.029 + 0.2, 2.229, places=9)

    def test_tng_headline_has_no_stored_output(self):
        # FLAG (unverified): the cell that runs the estimators on
        # the TNG sample (cell 18) has no stored output, and the
        # comparison cell (22) hardcodes tng_corr_d=2.234 etc.
        # The Step 3 table values therefore trace to no output
        # in the notebook.
        self.assertEqual(self.cells[18].get("outputs", []), [])
        self.assertEqual(self.cells[22].get("outputs", []), [])
        self.assertIn("tng_corr_d = 2.234", cell_source(self.cells[22]))
        self.assertIn("2.234", cell_source(self.cells[19]))
        # Its verdict arithmetic is at least self-consistent:
        self.assertEqual(verdict(2.234, 2.029, -0.214),
                         "scale-invariant")
        self.assertAlmostEqual(abs(2.234 - 2.029), 0.205, places=9)

    def test_tng_sample_is_localized_not_global(self):
        # FLAG: the 2000-subhalo sample behind Step 3 was fetched
        # order_by=-mass (most massive first, sequentially), and
        # its own stored diagnostics show a localized subset:
        # axis histograms with whole empty thirds, 5x5x5 occupancy
        # 0.06 (cell 27, assertion >0.8 failed) / 5.60% = 7 of
        # 125 cells (cell 40).  A uniform 2000-point sample would
        # occupy ~100% of cells.  Cell 41's "~45%" occupancy
        # claim matches neither stored value.
        self.assertIn("order_by=-mass", self.nb_src)
        self.assertIn("occupied cells: 0.06", self.nb_out)
        self.assertIn("5.60%", self.nb_out)
        self.assertIn("~45%", self.nb_src)
        self.assertAlmostEqual(0.056 * 125, 7.0, places=9)
        self.assertAlmostEqual(1 - (124 / 125) ** 2000, 1.0, places=6)
        # Extent normalisation then rescales this subset to fill
        # [0,1]: stored spans are 100%, 62%, 72% of the 75000 box
        # per axis, so "fraction of extent" != fraction of box.
        spans = (74999.6 - 7.746, 70193.5 - 23895.4,
                 55124.7 - 861.972)
        fracs = [s / 75000.0 for s in spans]
        self.assertAlmostEqual(fracs[0], 1.000, places=3)
        self.assertAlmostEqual(fracs[1], 0.617, places=3)
        self.assertAlmostEqual(fracs[2], 0.724, places=3)

    def test_four_incompatible_real_data_dimensions(self):
        # FLAG: four different "real/target" dimensions appear
        # with no reconciliation -- 2.082 (cell 1, actually the
        # mock clustered sample, file not found), 2.234 (Step 3,
        # localized mass-ordered sample), 0.335 (cell 40,
        # labelled "unbiased" but stored output says it fell back
        # to the active 2000-point session data), 1.431 (cell 52
        # pasted text, periodic estimator, N=7465).
        self.assertIn("not found. Running demonstration on mock",
                      self.nb_out)
        self.assertIn("REAL / Target Halos        | Global D = 2.082",
                      self.nb_out)
        self.assertIn("Correlation Dimension (D_corr): 0.335",
                      self.nb_out)
        self.assertIn("Using active session subhalo data with shape "
                      "(2000, 3)", self.nb_out)
        self.assertIn("REAL TNG100 (N=7465)", cell_source(self.cells[52]))
        self.assertIn("Global D = 1.431", cell_source(self.cells[52]))
        # Cell 40's verdict fails drift by 0.012 -- the mirror of
        # the Brownian pass margin.
        self.assertEqual(verdict(0.335, 0.586, -0.362),
                         "scale-dependent / unreliable")
        self.assertAlmostEqual(abs(-0.362) - SLOPE_TOL, 0.012,
                               places=9)

    def test_same_estimators_claim_vs_notebook(self):
        # FLAG: README/notebook discipline says same estimators,
        # same windows, every dataset.  In fact cell 1 uses a
        # different periodic estimator (16 radii, width-4 local
        # slopes, Poisson D=3.025 vs battery cube 2.918), cell 32
        # redefines both estimators for N~500 mass-threshold
        # samples, and sample sizes vary 500 / 2000 / 7465 /
        # 8000 / 16384 across the "real" runs.
        self.assertIn("corr_integral_periodic", self.nb_src)
        self.assertIn("n_r=16", self.nb_src)
        self.assertIn("Global D = 3.025", self.nb_out)
        self.assertGreaterEqual(self.nb_src.count("def corr_dim"), 2)
        self.assertGreaterEqual(self.nb_src.count("def box_dim"), 2)
        # Cell 32's stored table even calls D_corr=0.254 /
        # D_box=0.465 "scale-invariant" (agreement + drift only).
        self.assertIn("0.254", self.nb_out)
        self.assertEqual(verdict(0.254, 0.465, -0.113),
                         "scale-invariant")

    def test_window_claim_in_step3(self):
        # FLAG: Step 3 says scale-invariant "within the selected
        # scale window (2% to 30% of the box size)" -- no single
        # window is 2-30%: corr is 2-15% of extent, box 5-30%
        # of extent, and extent is not the box (see spans test).
        self.assertIn("2\\%$ to $30\\%$ of the box size", self.nb_src)
        self.assertEqual(CORR_WINDOW, (0.02, 0.15))
        self.assertEqual(BOX_WINDOW, (0.05, 0.30))

    def test_occupancy_test_arithmetic(self):
        # The pre-registered occupancy gate: G=5, assert >0.8.
        # Mock sample cell 3: 0.8480 = 106/125 cells (passes);
        # real localized sample: 7/125 (fails, stored
        # AssertionError).  Uniform N=500 would already expect
        # 98.2% occupancy, so the gate only catches gross
        # localization -- which is exactly what it caught, after
        # Step 3 had already drawn its conclusion.
        self.assertIn("occupied cells: 0.8480", self.nb_out)
        self.assertAlmostEqual(0.848 * 125, 106.0, places=9)
        self.assertAlmostEqual(1 - (124 / 125) ** 500, 0.982,
                               places=3)
        self.assertIn("AssertionError", json.dumps(
            self.cells[27].get("outputs", [])))
        self.assertIn("assert occupied > 0.8", self.nb_src)

    def test_unrelated_assembly_cells_not_in_readme(self):
        # Cells 35-38 are an assembly-index string experiment
        # (observed 10 vs shuffled mean 17.8378), absent from the
        # README contents table; its shuffle is unseeded
        # (random.sample, no seed), so those numbers cannot
        # reproduce exactly.
        self.assertIn("def assembly_ub", self.nb_src)
        self.assertIn("shuffled mean/min/max: 17.8378", self.nb_out)
        self.assertNotIn("assembly", self.readme.lower())
        self.assertNotIn("random.seed", self.nb_src)


if __name__ == "__main__":
    unittest.main()
