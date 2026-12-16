"""Worked experiment for research/top5-collection/C9-2026-TOPO-001_README.md.

What this computes
------------------
Checks the README's quantitative claims for internal consistency against
its structured entry (C9-2026-TOPO-001.json) and the top-5 manifest
(C9-MANIFEST-2026-0823-TOP5.json), read from the fetched copies under
../sources/topo-001/research/top5-collection/ (repo-layout path
research/top5-collection/ tried first): Layer 1, assembly score 0.89,
confidence 0.92, clusters 1/3/5/6, 669 AutoBaby cycles over
2026-06-15..2026-08-23, the pipeline/validation/risk/cross-link counts,
the TNG100-1 snapshot-99 512^3 grid arithmetic, the expected Pearson
r > 0.75 target, the 2R_vir neighbourhood, and the manifest totals
(2,860 cycles, mean score 0.856, layer split, cluster coverage).

It also reimplements, in the standard library only (no NumPy, no
Ripser, no network, no randomness), the persistent-homology method the
README invokes:

* Vietoris-Rips filtration of small point sets (square, filled
  triangle, 8- and 12-point circles, two clusters, a filament-like
  open chain, circle plus far outlier) with exact H0/H1 birth-death
  pairs from a GF(2) boundary-matrix reduction over vertices, edges
  and triangles.  H0 deaths are cross-checked against union-find /
  minimum-spanning-tree edge lengths.
* Derived quantities the entry names: persistence d-b, total H1
  persistence, bottleneck distance between diagrams (stability under
  a small deterministic perturbation), and a Gaussian persistence
  image on a fixed grid.
* A toy density-field filtration on a 3-node path showing what
  superlevel sets (peaks/filaments) versus literal sublevel sets of
  density actually record, and a scaled-square family showing the
  Pearson-correlation arithmetic behind an "r > 0.75" target.

What this does NOT show
-----------------------
Anything about the real cosmic web.  The repo directory contains no
code and no data: no TNG100-1 snapshot, no DESI DR1 or SDSS catalogue,
no density grid, no persistence diagram, no A_c values, and no measured
correlation.  Real survey/simulation data would be needed to test the
entry's central hypothesis A_c(halo) ~ total H1 persistence in a
2R_vir neighbourhood, the claimed Illustris/EAGLE/SDSS validation, or
the Lava SNN classification; none of that is recomputed here.  The toy
point sets demonstrate the mathematics of the method only -- an open
filament-like chain in fact has *zero* H1 persistence (H1 records
loops, not filaments as such; see FLAG in the chain test).  The 0.89
score and 0.92 confidence have no stated components or formula in any
of the three files, so they are checked only for agreement between
files, not reproduced.  "669 independent research cycles" likewise
has no cycle log in the directory to audit.
"""

import itertools
import json
import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first (test file under <repo>/tests/), then the sandbox
# fallback, which preserves the repo-relative path under sources/.
_SOURCE_DIRS = [
    _HERE.parent / "research" / "top5-collection",
    _HERE.parent / "sources" / "topo-001" / "research" / "top5-collection",
]
README_NAME = "C9-2026-TOPO-001_README.md"
JSON_NAME = "C9-2026-TOPO-001.json"
MANIFEST_NAME = "C9-MANIFEST-2026-0823-TOP5.json"

# Directory listing of research/top5-collection/ on master as fetched
# for this audit (8 files, no code): used only to check the README's
# Files/integration references against what is actually there.
REPO_DIR_LISTING = [
    "C9-2026-COMP-001.json",
    "C9-2026-CONSC-001.json",
    "C9-2026-COSMO-005.json",
    "C9-2026-QI-001.json",
    "C9-2026-TOPO-001.json",
    "C9-2026-TOPO-001_README.md",
    "C9-MANIFEST-2026-0823-TOP5.json",
    "c9_unified_startup_v5_fixed.sh",
]


def load_source(name):
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        name + " not found in: " + ", ".join(str(d) for d in _SOURCE_DIRS)
    )


# --- Vietoris-Rips persistent homology (stdlib reimplementation) ------
# Filtration value of a simplex = max pairwise distance (diameter);
# vertices enter at 0.  Simplices sorted by (value, dimension, tuple)
# so faces precede cofaces at equal value.  Standard GF(2) reduction
# of the boundary matrix; only positive-persistence H0/H1 bars kept.

def vr_bars(points):
    n = len(points)

    def dist(i, j):
        return math.dist(points[i], points[j])

    simplices = [(0.0, 0, (i,)) for i in range(n)]
    for i, j in itertools.combinations(range(n), 2):
        simplices.append((dist(i, j), 1, (i, j)))
    for tri in itertools.combinations(range(n), 3):
        filt = max(dist(a, b) for a, b in itertools.combinations(tri, 2))
        simplices.append((filt, 2, tri))
    simplices.sort(key=lambda s: (s[0], s[1], s[2]))
    index = {s[2]: k for k, s in enumerate(simplices)}

    low_to_col = {}
    pairs = {}      # birth simplex index -> death simplex index
    killed = set()  # death simplex indices
    for j, (filt, dim, sim) in enumerate(simplices):
        if dim == 0:
            col = set()
        else:
            col = {index[tuple(x for x in sim if x != v)] for v in sim}
        while col:
            low = max(col)
            if low in low_to_col:
                col ^= low_to_col[low]
            else:
                low_to_col[low] = col
                pairs[low] = j
                killed.add(j)
                break

    bars = {0: [], 1: []}
    for i, (filt, dim, sim) in enumerate(simplices):
        if dim > 1:
            continue
        if i in pairs:
            death = simplices[pairs[i]][0]
            if death > filt:
                bars[dim].append((filt, death))
        elif i not in killed:
            bars[dim].append((filt, math.inf))
    for dim in bars:
        bars[dim].sort()
    return bars


def h0_deaths_union_find(points):
    """Independent H0 check: finite H0 deaths = MST edge lengths."""
    n = len(points)
    edges = sorted(
        (math.dist(points[i], points[j]), i, j)
        for i, j in itertools.combinations(range(n), 2)
    )
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    deaths = []
    for length, i, j in edges:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
            deaths.append(length)
    return sorted(deaths)


def total_persistence(bars):
    return sum(d - b for b, d in bars if math.isfinite(d))


def bottleneck(diagram_a, diagram_b):
    """Bottleneck distance for small finite diagrams (brute force).

    Points may match each other (L-infinity cost) or the diagonal
    (cost = persistence/2).  Exact via permutation search on the
    padded diagrams; only used on <=2-point diagrams here.
    """
    a = list(diagram_a)
    b = list(diagram_b)
    # Pad each side with diagonal projections of the other side.
    a_pad = a + [((x + y) / 2, (x + y) / 2) for x, y in b]
    b_pad = b + [((x + y) / 2, (x + y) / 2) for x, y in a]
    best = math.inf
    for perm in itertools.permutations(range(len(b_pad))):
        cost = max(
            max(abs(a_pad[i][0] - b_pad[perm[i]][0]),
                abs(a_pad[i][1] - b_pad[perm[i]][1]))
            for i in range(len(a_pad))
        ) if a_pad else 0.0
        best = min(best, cost)
    return best


def persistence_image(bars, grid=20, extent=2.0, sigma=0.15):
    """Gaussian persistence image over (birth, persistence), weight d-b."""
    image = [[0.0] * grid for _ in range(grid)]
    cell = extent / grid
    for birth, death in bars:
        if not math.isfinite(death):
            continue
        pers = death - birth
        for gy in range(grid):
            cy = (gy + 0.5) * cell
            for gx in range(grid):
                cx = (gx + 0.5) * cell
                image[gy][gx] += pers * math.exp(
                    -((cx - birth) ** 2 + (cy - pers) ** 2)
                    / (2 * sigma ** 2)
                )
    return image


def pearson(xs, ys):
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs)
                    * sum((y - my) ** 2 for y in ys))
    return num / den


def graph_h0_bars(values, edges, superlevel=True):
    """H0 bars of a threshold filtration of a graph with node values.

    Superlevel: nodes enter in decreasing value order (density peaks
    first); sublevel: increasing order.  Elder rule: the component
    born earlier (in filtration order) survives a merge.  Bars are
    returned as (birth_value, death_value) in the original units.
    """
    order = sorted(range(len(values)),
                   key=lambda i: -values[i] if superlevel else values[i])
    parent = {}
    birth = {}
    active = set()
    bars = []

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for node in order:
        parent[node] = node
        birth[node] = values[node]
        active.add(node)
        for a, b in edges:
            if node not in (a, b):
                continue
            other = b if a == node else a
            if other not in active:
                continue
            ra, rb = find(node), find(other)
            if ra == rb:
                continue
            # Elder = born earlier in filtration order.
            if superlevel:
                elder, younger = (ra, rb) if birth[ra] >= birth[rb] \
                    else (rb, ra)
            else:
                elder, younger = (ra, rb) if birth[ra] <= birth[rb] \
                    else (rb, ra)
            if birth[younger] != values[node]:
                bars.append((birth[younger], values[node]))
            parent[younger] = elder
    roots = {find(i) for i in active}
    for root in roots:
        bars.append((birth[root], math.inf if superlevel else -math.inf))
    return sorted(bars, key=lambda bar: -bar[0] if superlevel else bar[0])


CIRCLE8 = [(math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8))
           for k in range(8)]
CIRCLE12 = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12))
            for k in range(12)]
SQUARE = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
CHAIN = [(float(i), 0.05 if i % 2 else -0.05) for i in range(8)]
TWO_CLUSTERS = [(0.0, 0.0), (0.1, 0.0), (0.0, 0.1),
                (5.0, 0.0), (5.1, 0.0), (5.0, 0.1)]


class TestReadmeJsonManifestConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_NAME)
        cls.entry = json.loads(load_source(JSON_NAME))
        cls.manifest = json.loads(load_source(MANIFEST_NAME))

    def test_header_score_confidence_layer_clusters(self):
        self.assertIn("Layer 1 | Assembly Score: 0.89 | Confidence: 0.92",
                      self.readme)
        self.assertEqual(self.entry["entry_id"], "C9-2026-TOPO-001")
        self.assertEqual(self.entry["layer"], 1)
        self.assertEqual(self.entry["assembly_score"], 0.89)
        self.assertEqual(self.entry["confidence"], 0.92)
        self.assertEqual(self.entry["clusters"], [1, 3, 5, 6])
        for cluster in (1, 3, 5, 6):
            self.assertIn("**Cluster %d" % cluster, self.readme)
        # Audit trail repeats the same two numbers in both files.
        self.assertEqual(self.entry["audit_trail"]["score"], 0.89)
        self.assertEqual(self.entry["audit_trail"]["confidence"], 0.92)
        self.assertIn("**Score**: 0.89", self.readme)
        self.assertIn("**Confidence**: 0.92", self.readme)
        self.assertAlmostEqual(0.92 - 0.89, 0.03, places=12)
        # FLAG: neither 0.89 nor 0.92 has stated components, weights or
        # a formula in README, JSON or manifest -- they cannot be
        # reproduced, only checked for cross-file agreement (above).
        for text in (self.readme, json.dumps(self.entry)):
            self.assertNotIn("0.89 =", text)
            self.assertNotIn("weighted", text.lower())

    def test_cycles_and_dates(self):
        self.assertIn("**669 independent research cycles**", self.readme)
        self.assertIn("Formalized 2026-08-23 from 669 AutoBaby research "
                      "cycles", self.readme)
        self.assertEqual(self.entry["source"]["cycles"], 669)
        self.assertEqual(self.entry["date_discovered"], "2026-08-23")
        self.assertEqual(self.entry["date_formalized"], "2026-08-23")
        self.assertEqual(self.entry["source"]["corpus_span"],
                         "2026-06-15 to 2026-08-23")
        span = (date(2026, 8, 23) - date(2026, 6, 15)).days
        self.assertEqual(span, 69)          # 70 days inclusive
        self.assertAlmostEqual(669 / 70, 9.557143, places=6)
        # FLAG: "independent" is unverifiable from the package -- no
        # cycle log is in the directory, and the stated backend is a
        # single small model plus fallback.  Asserted as transcribed.
        self.assertEqual(self.entry["source"]["backend"],
                         "llama3.2:1b + nemicron-550 fallback")
        self.assertNotIn("cycle_log", " ".join(REPO_DIR_LISTING))

    def test_pipeline_step_count(self):
        # FLAG (count mismatch): heading says "5 Steps" but the diagram
        # has 6 stages joined by 5 arrows, and the JSON methodology
        # pipeline lists 6 items.  True counts asserted, not "fixed".
        self.assertIn("### The Pipeline (5 Steps)", self.readme)
        section = self.readme.split("### The Pipeline")[1].split("---")[0]
        self.assertEqual(section.count("↓"), 5)
        stages = [line.strip() for line in section.splitlines()
                  if line.strip() and line.strip() not in ("```", "↓")
                  and not line.startswith(" (5 Steps)")]
        self.assertEqual(len(stages), 6)
        self.assertEqual(len(self.entry["methodology"]["pipeline"]), 6)
        self.assertIn("Persistent homology (H₀ + H₁ computation)", section)
        # FLAG: H2 (voids) is never computed in either file, although
        # the overview lists voids as part of the cosmic web.
        self.assertIn("clusters, filaments, sheets, voids", self.readme)
        self.assertNotIn("H₂", self.readme)
        self.assertNotIn("H2", json.dumps(self.entry))

    def test_validation_plan_and_grid_arithmetic(self):
        rows = re.findall(r"^\| [1-4] \|", self.readme, re.M)
        self.assertEqual(len(rows), 4)
        self.assertIn("TNG100-1 snapshot 99, 512³ density grid", self.readme)
        self.assertIn("Expected correlation: **r > 0.75**", self.readme)
        val = self.entry["cloud9_integration"]["validation_against_tng"]
        self.assertEqual(val["snapshot"], "TNG100-1, snapshot 99 (z=0)")
        self.assertEqual(val["expected_correlation"], "> 0.75 (Pearson)")
        # 512^3 grid: voxel count and raw memory footprint.
        self.assertEqual(512 ** 3, 134_217_728)
        self.assertEqual(512 ** 3 * 4, 536_870_912)        # float32 bytes
        self.assertEqual(512 ** 3 * 4 // 1024 ** 2, 512)   # = 512 MiB
        self.assertEqual(512 ** 3 * 8 // 1024 ** 3, 1)     # float64 = 1 GiB
        # r > 0.75 means r^2 > 0.5625 of variance, if it were measured.
        self.assertAlmostEqual(0.75 ** 2, 0.5625, places=12)
        # 2R_vir neighbourhood: 4x the area, 8x the volume of R_vir.
        self.assertIn("2R_vir", self.readme)
        self.assertEqual(2 ** 2, 4)
        self.assertEqual(2 ** 3, 8)
        self.assertIn("10^10 M_sun", val["halos"])
        self.assertEqual(10 ** 10, 10_000_000_000)

    def test_halo_count_discrepancy(self):
        # FLAG (scope mismatch): validation block says "2000+ quiescent
        # halos", but next_experiments[0] -- the actual first run --
        # says 50 quiescent halos, a factor of >=40 smaller.  Neither
        # number is derived anywhere; both asserted as printed.
        val = self.entry["cloud9_integration"]["validation_against_tng"]
        self.assertIn("2000+ quiescent halos", val["halos"])
        self.assertIn("for 50 quiescent halos",
                      self.entry["next_experiments"][0])
        self.assertGreaterEqual(2000 / 50, 40)
        self.assertEqual(len(self.entry["next_experiments"]), 4)

    def test_results_claimed_but_validation_still_planned(self):
        # FLAG (internal tension, the entry's biggest): the abstract
        # and results state validation/correlation as accomplished --
        # "validated against Illustris/EAGLE simulations and SDSS
        # observational catalogs", "Filament persistence correlates
        # with halo assembly history in IllustrisTNG", SDSS images
        # "recover known supercluster topology" -- while the README
        # validation plan, the "> 0.75" *expected* correlation, the
        # next_experiments list and "Next review: upon completion of
        # TNG100-1 persistence correlation experiment" all put the
        # test in the future.  No measured r value appears anywhere.
        self.assertIn("validated against Illustris/EAGLE",
                      self.entry["abstract"])
        self.assertIn("correlates with halo assembly history",
                      self.entry["results"]["simulation_validation"])
        self.assertIn("recover known supercluster topology",
                      self.entry["results"]["observational_agreement"])
        self.assertIn("Next review: upon completion of TNG100-1 "
                      "persistence correlation experiment", self.readme)
        self.assertIn("Hypothesis:", self.readme)
        for text in (self.readme, json.dumps(self.entry)):
            self.assertIsNone(re.search(r"r\s*=\s*0\.\d", text))
            self.assertIsNone(re.search(r"Pearson r of 0\.\d", text))

    def test_cross_links_risks_references(self):
        links = self.entry["cross_cluster_links"]
        self.assertEqual([x["target"] for x in links],
                         ["C9-2026-QG-005", "C9-2026-COSMO-003",
                          "C9-2026-NEURO-002"])
        for link in links:
            self.assertIn(link["target"], self.readme)
        risks_section = self.readme.split("### Risks")[1].split("---")[0]
        self.assertEqual(len(re.findall(r"^[1-4]\. \*\*", risks_section,
                                        re.M)), 4)
        self.assertEqual(len(self.entry["risks_and_limitations"]), 4)
        self.assertIn("O(n³)", self.readme)
        self.assertIn("O(n^3)", self.entry["risks_and_limitations"][0])
        refs = self.entry["references"]
        self.assertEqual(len(refs), 4)
        years = [int(re.search(r"\((\d{4})\)", r).group(1)) for r in refs]
        self.assertEqual(years, [2011, 2019, 2017, 2017])
        # FLAG: the README has no references section at all, although
        # its audit rationale leans on "peer-reviewed precedent" --
        # the four citations exist only in the JSON.
        self.assertIn("peer-reviewed precedent", self.readme)
        self.assertNotIn("DisPerSE", self.readme)
        self.assertNotIn("Pranav", self.readme)

    def test_files_and_integration_references(self):
        # FLAG: Files table lists `README.md`, but the actual file is
        # C9-2026-TOPO-001_README.md; and "How to Integrate" invokes
        # c9_librarian.py, which is not in the repo directory (no code
        # files there at all beyond a startup shell script).
        self.assertIn("| `README.md` | This document |", self.readme)
        self.assertIn(README_NAME, REPO_DIR_LISTING)
        self.assertNotIn("README.md", REPO_DIR_LISTING)
        self.assertIn("python3 c9_librarian.py --index "
                      "C9-2026-TOPO-001.json", self.readme)
        self.assertNotIn("c9_librarian.py", REPO_DIR_LISTING)
        self.assertIn(JSON_NAME, REPO_DIR_LISTING)
        self.assertEqual(len(REPO_DIR_LISTING), 8)

    def test_manifest_arithmetic_and_rank(self):
        entries = self.manifest["entries"]
        meta = self.manifest["meta"]
        self.assertEqual(len(entries), 5)
        self.assertEqual(meta["total_entries"], 5)
        self.assertEqual(sum(e["cycles"] for e in entries), 2860)
        self.assertEqual(meta["total_research_cycles"], 2860)
        mean = sum(e["score"] for e in entries) / len(entries)
        self.assertAlmostEqual(mean, 0.856, places=12)
        self.assertEqual(meta["mean_score"], 0.856)
        layers = [e["layer"] for e in entries]
        self.assertEqual((layers.count(1), layers.count(2)), (4, 1))
        self.assertEqual(meta["layer_distribution"], {"L1": 4, "L2": 1})
        union = sorted(set().union(*[set(e["clusters"]) for e in entries]))
        self.assertEqual(union, [1, 2, 3, 4, 5, 6, 8])
        self.assertEqual(meta["cluster_coverage"], union)
        self.assertEqual(meta["missing_cluster"], 7)
        topo = next(e for e in entries
                    if e["entry_id"] == "C9-2026-TOPO-001")
        self.assertEqual((topo["score"], topo["cycles"], topo["layer"],
                          topo["clusters"], topo["file"]),
                         (0.89, 669, 1, [1, 3, 5, 6], JSON_NAME))
        # TOPO-001 is 3rd of 5 by score, 1st by cycles.
        scores = sorted((e["score"] for e in entries), reverse=True)
        self.assertEqual(scores, [0.93, 0.91, 0.89, 0.84, 0.71])
        self.assertEqual(scores.index(0.89), 2)
        self.assertEqual(max(e["cycles"] for e in entries), 669)


class TestVietorisRipsPersistence(unittest.TestCase):
    def test_square_exact_bars(self):
        bars = vr_bars(SQUARE)
        # H1 loop born when the 4th side closes (1.0), filled by the
        # diagonal triangles at sqrt(2): persistence sqrt(2)-1.
        self.assertEqual(len(bars[1]), 1)
        birth, death = bars[1][0]
        self.assertAlmostEqual(birth, 1.0, places=12)
        self.assertAlmostEqual(death, math.sqrt(2), places=12)
        self.assertAlmostEqual(death - birth, 0.4142135623730951, places=12)
        finite_h0 = sorted(d for b, d in bars[0] if math.isfinite(d))
        self.assertEqual(finite_h0, [1.0, 1.0, 1.0])
        self.assertEqual(sum(1 for b, d in bars[0] if math.isinf(d)), 1)

    def test_filled_triangle_has_no_h1(self):
        tri = [(0.0, 0.0), (1.0, 0.0), (0.5, math.sqrt(3) / 2)]
        bars = vr_bars(tri)
        # The 2-simplex enters at the same scale as the last edge, so
        # the would-be loop has zero persistence and is not recorded.
        self.assertEqual(bars[1], [])
        self.assertEqual(sorted(d for b, d in bars[0] if math.isfinite(d)),
                         [1.0, 1.0])

    def test_circle8_exact_bars(self):
        bars = vr_bars(CIRCLE8)
        chord = 2 * math.sin(math.pi / 8)          # neighbour distance
        self.assertAlmostEqual(chord, 0.7653668647301795, places=12)
        finite_h0 = sorted(d for b, d in bars[0] if math.isfinite(d))
        self.assertEqual(len(finite_h0), 7)        # n-1 merges
        for death in finite_h0:
            self.assertAlmostEqual(death, chord, places=9)
        self.assertEqual(len(bars[1]), 1)
        birth, death = bars[1][0]
        self.assertAlmostEqual(birth, chord, places=9)
        self.assertAlmostEqual(death, 2 * math.cos(math.pi / 8), places=9)
        self.assertAlmostEqual(death, 1.8477590650225735, places=9)
        self.assertAlmostEqual(total_persistence(bars[1]),
                               1.082392200292394, places=9)

    def test_circle12_denser_sampling(self):
        bars = vr_bars(CIRCLE12)
        self.assertEqual(len(bars[1]), 1)
        birth, death = bars[1][0]
        self.assertAlmostEqual(birth, 2 * math.sin(math.pi / 12), places=9)
        self.assertAlmostEqual(death, math.sqrt(3), places=9)
        # Denser sampling of the same loop: earlier birth, and total
        # H1 persistence grows (1.2144 vs the octagon's 1.0824) --
        # total persistence is sampling-dependent, which any
        # A_c ~ total-persistence comparison must normalise for.
        self.assertAlmostEqual(total_persistence(bars[1]),
                               1.2144127173638353, places=9)
        self.assertGreater(total_persistence(bars[1]),
                           total_persistence(vr_bars(CIRCLE8)[1]))

    def test_h0_deaths_match_union_find_mst(self):
        for points in (SQUARE, CIRCLE8, CIRCLE12, CHAIN, TWO_CLUSTERS):
            bars = vr_bars(points)
            finite = sorted(d for b, d in bars[0] if math.isfinite(d))
            mst = h0_deaths_union_find(points)
            self.assertEqual(len(finite), len(points) - 1)
            self.assertEqual(len(mst), len(points) - 1)
            for got, expected in zip(finite, mst):
                self.assertAlmostEqual(got, expected, places=9)
            # Exactly one component survives forever (connected input).
            self.assertEqual(
                sum(1 for b, d in bars[0] if math.isinf(d)), 1)

    def test_two_clusters_long_h0_bar(self):
        bars = vr_bars(TWO_CLUSTERS)
        finite = sorted(d for b, d in bars[0] if math.isfinite(d))
        # Four within-cluster merges at 0.1, one between-cluster merge
        # at the 4.9 gap: the long H0 bar is the cluster separation,
        # the toy analogue of "connectivity across scales".
        self.assertEqual(len(finite), 5)
        for death in finite[:4]:
            self.assertAlmostEqual(death, 0.1, places=9)
        self.assertAlmostEqual(finite[4], 4.9, places=9)
        self.assertEqual(bars[1], [])
        self.assertAlmostEqual(finite[4] / finite[0], 49.0, places=9)

    def test_filament_chain_has_zero_h1(self):
        bars = vr_bars(CHAIN)
        spacing = math.sqrt(1.0 ** 2 + 0.1 ** 2)
        finite = sorted(d for b, d in bars[0] if math.isfinite(d))
        self.assertEqual(len(finite), 7)
        for death in finite:
            self.assertAlmostEqual(death, spacing, places=9)
        # FLAG (method/claim mismatch): an open filament-like chain --
        # the very structure the entry wants to measure -- has NO H1
        # bar at all; total H1 persistence is exactly 0, while a ring
        # (a loop/void boundary, not a filament) scores 1.0824.  H1
        # persistence measures loops enclosing underdense regions;
        # identifying it with filament robustness, as the README/JSON
        # do ("H1 (1-cycles / filament loops)", "d-b (filament
        # robustness)"), needs the density-field (superlevel/cubical)
        # construction, not raw point-cloud H1 -- a distinction the
        # entry never makes explicit.
        self.assertEqual(bars[1], [])
        self.assertEqual(total_persistence(bars[1]), 0.0)
        self.assertGreater(total_persistence(vr_bars(CIRCLE8)[1]), 1.0)

    def test_far_outlier_leaves_h1_unchanged(self):
        base = vr_bars(CIRCLE8)
        with_outlier = vr_bars(CIRCLE8 + [(10.0, 0.0)])
        # H1 loop untouched (outlier simplices enter at >= 9.0); the
        # outlier shows up as one extra long H0 bar dying at 9.0.
        self.assertEqual(len(with_outlier[1]), 1)
        self.assertAlmostEqual(with_outlier[1][0][0], base[1][0][0],
                               places=9)
        self.assertAlmostEqual(with_outlier[1][0][1], base[1][0][1],
                               places=9)
        finite = sorted(d for b, d in with_outlier[0]
                        if math.isfinite(d))
        self.assertEqual(len(finite), 8)
        self.assertAlmostEqual(finite[-1], 9.0, places=9)

    def test_total_persistence_scaling_and_correlation_arithmetic(self):
        scales = [1.0, 2.0, 3.0, 4.0, 5.0]
        totals = []
        for s in scales:
            square = [(s * x, s * y) for x, y in SQUARE]
            totals.append(total_persistence(vr_bars(square)[1]))
        for s, total in zip(scales, totals):
            self.assertAlmostEqual(total, s * (math.sqrt(2) - 1), places=9)
        # Pearson arithmetic behind an "r > 0.75" claim, toy version:
        # perfectly monotone toy data gives r = 1; reversed gives -1.
        # This validates the statistic, not the A_c hypothesis -- no
        # halo A_c values exist in the repo to correlate against.
        self.assertAlmostEqual(pearson(scales, totals), 1.0, places=12)
        self.assertAlmostEqual(pearson(scales, totals[::-1]), -1.0,
                               places=12)
        self.assertGreater(pearson(scales, totals), 0.75)

    def test_bottleneck_stability_under_perturbation(self):
        perturbed = []
        for k in range(8):
            radius = 1.0 + 0.01 * ((k % 3) - 1)
            angle = 2 * math.pi * k / 8 + 0.01 * k
            perturbed.append((radius * math.cos(angle),
                              radius * math.sin(angle)))
        diagram_a = vr_bars(CIRCLE8)[1]
        diagram_b = vr_bars(perturbed)[1]
        self.assertEqual(len(diagram_b), 1)
        # Stability theorem in miniature: a <=~0.014 perturbation of
        # the points moves the H1 diagram by ~0.0132 in bottleneck
        # distance -- the property the audit rationale cites.
        dist = bottleneck(diagram_a, diagram_b)
        self.assertAlmostEqual(dist, 0.0131567624737755, places=9)
        self.assertLess(dist, 0.02)
        self.assertAlmostEqual(bottleneck(diagram_a, diagram_a), 0.0,
                               places=12)
        # Against the empty diagram, cost is half the persistence.
        square_bar = vr_bars(SQUARE)[1]
        self.assertAlmostEqual(bottleneck(square_bar, []),
                               (math.sqrt(2) - 1) / 2, places=12)
        self.assertAlmostEqual(bottleneck([], []), 0.0, places=12)

    def test_persistence_image(self):
        circle_image = persistence_image(vr_bars(CIRCLE8)[1])
        chain_image = persistence_image(vr_bars(CHAIN)[1])
        circle_mass = sum(sum(row) for row in circle_image)
        chain_mass = sum(sum(row) for row in chain_image)
        self.assertGreater(circle_mass, 0.0)
        # The filament chain's persistence image is identically zero
        # (same FLAG as the chain test): an SNN fed H1 persistence
        # images of open filaments would see a blank map.
        self.assertEqual(chain_mass, 0.0)
        # Peak cell sits near (birth, persistence) = (0.765, 1.082).
        peak = max((circle_image[gy][gx], gx, gy)
                   for gy in range(20) for gx in range(20))
        _, gx, gy = peak
        self.assertAlmostEqual((gx + 0.5) * 0.1, 0.7653668647301795,
                               delta=0.15)
        self.assertAlmostEqual((gy + 0.5) * 0.1, 1.082392200292394,
                               delta=0.15)

    def test_simplex_counts_and_scaling_claim(self):
        def counts(n):
            return (n, n * (n - 1) // 2, n * (n - 1) * (n - 2) // 6)
        self.assertEqual(counts(8), (8, 28, 56))
        self.assertEqual(counts(12), (12, 66, 220))
        self.assertEqual(counts(100), (100, 4_950, 161_700))
        self.assertEqual(counts(1000), (1000, 499_500, 166_167_000))
        # Triangle count grows ~cubically: x10 points -> ~x1028
        # triangles, consistent with the stated naive O(n^3) risk.
        ratio = counts(1000)[2] / counts(100)[2]
        self.assertAlmostEqual(ratio, 1027.625232, places=6)
        # FLAG: applied literally to the 512^3 grid (n = 134,217,728
        # voxels), O(n^3) is ~2.42e24 operations -- the entry never
        # defines n (points? voxels? simplices?) nor quantifies
        # "near-linear" for Ripser, so the scaling claim is a
        # qualitative warning, not a reproducible estimate.  Cubical
        # persistence on the grid is a different complex from the
        # Vietoris-Rips complex the JSON pipeline names (see below).
        self.assertAlmostEqual((512 ** 3) ** 3 / 1e24, 2.4179, places=4)


class TestDensityFiltrationDirection(unittest.TestCase):
    # Two density peaks (10 and 9) joined by a saddle (2): the toy
    # analogue of two halos joined by a filament.
    VALUES = [10.0, 2.0, 9.0]
    EDGES = [(0, 1), (1, 2)]

    def test_superlevel_sets_record_peaks(self):
        bars = graph_h0_bars(self.VALUES, self.EDGES, superlevel=True)
        # Elder peak (10) survives; younger peak (9) dies at the
        # saddle (2): persistence 9-2 = 7 in density units.
        self.assertEqual(len(bars), 2)
        self.assertEqual(bars[0], (10.0, math.inf))
        self.assertEqual(bars[1], (9.0, 2.0))
        self.assertEqual(bars[1][0] - bars[1][1], 7.0)

    def test_literal_sublevel_sets_invert_the_signal(self):
        bars = graph_h0_bars(self.VALUES, self.EDGES, superlevel=False)
        # FLAG (sign convention): the README/JSON specify "sublevel
        # sets of density field".  Taken literally, the filtration
        # starts in the void/saddle (2) and both peaks merge at birth
        # with zero persistence -- the only surviving bar is born at
        # the density minimum.  Filament/peak persistence requires
        # superlevel sets of density (equivalently sublevel sets of
        # -density); the entry never states the sign flip.
        self.assertEqual(bars, [(2.0, -math.inf)])
        readme = load_source(README_NAME)
        entry = json.loads(load_source(JSON_NAME))
        self.assertIn("Filtration (sublevel sets of density field)", readme)
        self.assertIn("Sublevel sets of density field via Vietoris-Rips "
                      "or alpha-complexes",
                      entry["methodology"]["pipeline"][1])
        # FLAG (construction conflation): sublevel sets belong to a
        # cubical complex on a grid; Vietoris-Rips/alpha complexes
        # belong to a point cloud.  The pipeline step offers them as
        # interchangeable alternatives for the same filtration, and
        # the validation plan then names CubicalRipser -- the two
        # constructions give different diagrams (cf. chain test).
        self.assertIn("Ripser / CubicalRipser", readme)

    def test_smoothing_reduces_peak_saddle_contrast(self):
        # Kernel-bias risk in miniature: one pass of neighbour
        # averaging [10,2,9] -> [6,7,5.5] turns the saddle into the
        # maximum, so both peaks merge at birth and superlevel peak
        # persistence collapses from 7 to exactly 0 -- smoothing
        # width really does move (here, erase) diagram features.
        smoothed = [(10.0 + 2.0) / 2, (10.0 + 2.0 + 9.0) / 3,
                    (2.0 + 9.0) / 2]
        self.assertEqual(smoothed, [6.0, 7.0, 5.5])
        bars = graph_h0_bars(smoothed, self.EDGES, superlevel=True)
        finite = [(b, d) for b, d in bars if math.isfinite(d)]
        self.assertEqual(finite, [])
        self.assertEqual(bars, [(7.0, math.inf)])


if __name__ == "__main__":
    unittest.main()
