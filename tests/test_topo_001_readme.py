"""Worked experiment and audit checks for the C9-2026-TOPO-001 entry.

What this computes
------------------
Checks the README, structured research entry, and top-5 manifest for
consistency. It verifies the revised hypothesis/proposed-validation
status; the distinction between established TDA methods and untested
Cloud-9 claims; the historical, uncalibrated score and confidence;
the interpretation of 669 automated synthesis cycles; the proposed
validation protocol; references and cross-links; and the manifest's
historical catalogue statistics and explicit qualifications.

It also reimplements, in the standard library only (no NumPy, no
Ripser, no network, no randomness), small illustrative persistence
calculations: Vietoris-Rips filtrations for toy point sets, H0 checks
against union-find/minimum-spanning-tree edge lengths, persistence
summaries and images, bottleneck stability under a deterministic
perturbation, and a toy density-field filtration showing the
difference between superlevel and literal sublevel conventions.

What this does NOT show
-----------------------
Anything about the real cosmic web or the Cloud-9 A_c hypothesis.
The toy point sets and density field demonstrate mathematical
properties only; they are not cosmological simulation or observational
results. No reproducible Cloud-9 persistence-versus-A_c correlation,
independent validation, or classifier improvement is established by
these tests. The original score, confidence, layer label, and synthesis
cycle count are retained as historical catalogue metadata only; they
are not calibrated probabilities, scientific evidence tiers,
independent experiments, or empirical replications.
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

    def test_header_scores_are_explicitly_historical(self):
        self.assertIn("C9-2026-TOPO-001", self.readme)
        self.assertIn("hypothesis / proposed validation", self.readme)
        self.assertEqual(self.entry["entry_id"], "C9-2026-TOPO-001")
        self.assertEqual(self.entry["research_status"],
                         "hypothesis_proposed_validation")
        self.assertEqual(self.entry["assembly_score"], 0.89)
        self.assertEqual(self.entry["confidence"], 0.92)
        self.assertIn("not calibrated probabilities", 
                      self.entry["score_interpretation"])
        self.assertIn("historical internal heuristic values", self.readme)
        self.assertEqual(self.entry["clusters"], [1, 3, 5, 6])

    def test_cycle_count_is_not_misrepresented_as_replication(self):
        self.assertEqual(self.entry["source"]["cycles"], 669)
        self.assertIn("automated synthesis activity",
                      self.entry["source"]["interpretation"])
        self.assertIn("automated research cycles", self.readme)
        self.assertIn("not a count of independent experiments",
                      self.entry["source"]["interpretation"])
        self.assertIn("not constitute 669 independent experiments",
                      self.readme)
        self.assertEqual(self.entry["date_formalized"], "2026-08-23")
        self.assertEqual(self.entry["source"]["corpus_span"],
                         "2026-06-15 to 2026-08-23")

    def test_pipeline_distinguishes_density_and_point_cloud_routes(self):
        alternatives = self.entry["methodology"]["alternatives"]
        self.assertEqual(len(alternatives), 2)
        self.assertEqual(alternatives[0]["route"],
                         "gridded_scalar_density_field")
        self.assertIn("Cubical complex", alternatives[0]["construction"])
        self.assertEqual(alternatives[1]["route"],
                         "discrete_particle_or_galaxy_sample")
        self.assertIn("Vietoris-Rips", alternatives[1]["construction"])
        self.assertIn("interchangeable",
                      alternatives[1]["filtration"])
        self.assertIn("Two distinct computational routes", self.readme)
        self.assertIn("cubical complex", self.readme.lower())

    def test_validation_protocol_is_pre_registered_and_reproducible(self):
        plan = self.entry["validation_plan"]
        self.assertEqual(len(plan), 7)
        self.assertIn("Freeze simulation release", plan[0])
        self.assertIn("density contrast", plan[1])
        self.assertIn("Pre-register one primary", plan[2])
        self.assertIn("matched Lambda-CDM controls", plan[4])
        self.assertIn("held-out halos", plan[5])
        self.assertIn("Only then test machine-learning", plan[6])
        self.assertIn("r > 0.75", self.readme)
        self.assertIn("planning target only", self.readme.lower())
        self.assertNotIn("Expected correlation:", self.readme)

    def test_unverified_halo_counts_are_not_asserted_as_results(self):
        self.assertNotIn("validation_against_tng",
                         self.entry["cloud9_integration"])
        self.assertNotIn("2000+ quiescent halos", self.readme)
        self.assertNotIn("for 50 quiescent halos", json.dumps(self.entry))
        self.assertEqual(len(self.entry["validation_plan"]), 7)

    def test_empirical_validation_claims_are_withdrawn(self):
        self.assertEqual(self.entry["results"]["empirical_cloud9_results"], [])
        self.assertIn("No reproducible Cloud-9", self.entry["results"]["status"])
        self.assertIn("No reproducible Cloud-9 result", self.entry["abstract"])
        # The README retains the historical claim only to mark it as
        # unsubstantiated; the JSON places it under not_demonstrated.
        self.assertIn("validated against Illustris/EAGLE", self.readme)
        self.assertIn("Not substantiated here", self.readme)
        not_demonstrated = self.entry["evidence_status"]["not_demonstrated"]
        self.assertTrue(any("validated against Illustris/EAGLE" in item
                            for item in not_demonstrated))
        for text in (self.readme, json.dumps(self.entry)):
            self.assertNotIn("SDSS images", text)
            self.assertNotRegex(text, r"Pearson r of 0\.\d")

    def test_cross_links_risks_and_references_are_consistent(self):
        links = self.entry["cross_cluster_links"]
        targets = [x["target"] for x in links]
        self.assertEqual(targets, ["C9-2026-QG-005",
                                   "C9-2026-COSMO-003",
                                   "C9-2026-NEURO-002"])
        self.assertIn("Cross-cluster links", self.readme)
        self.assertEqual(len(self.entry["risks_and_limitations"]), 7)
        for phrase in ("Pranav", "Wilding", "Xu"):
            self.assertIn(phrase, self.readme)
        self.assertEqual(len(self.entry["references"]), 3)
        for reference in self.entry["references"]:
            self.assertIn("doi", reference)
            self.assertTrue(reference["doi"])

    def test_files_and_integration_references_are_real(self):
        self.assertIn(README_NAME, REPO_DIR_LISTING)
        self.assertIn(JSON_NAME, REPO_DIR_LISTING)
        self.assertNotIn("c9_librarian.py", self.readme)
        self.assertNotIn("python3 c9_librarian.py", self.readme)

    def test_manifest_historical_catalogue_statistics_and_qualifications(self):
        entries = self.manifest["entries"]
        meta = self.manifest["meta"]
        self.assertEqual(len(entries), 5)
        self.assertEqual(meta["total_entries"], 5)
        self.assertEqual(sum(e["cycles"] for e in entries), 2860)
        self.assertEqual(meta["total_research_cycles"], 2860)
        self.assertIn("not a count of independent experiments",
                      meta["historical_statistics_interpretation"]
                      ["total_research_cycles"])
        mean = sum(e["score"] for e in entries) / len(entries)
        self.assertAlmostEqual(mean, 0.856, places=12)
        self.assertEqual(meta["mean_score"], 0.856)
        self.assertIn("historical internal heuristic scores",
                      meta["historical_statistics_interpretation"]
                      ["mean_score"])
        layers = [e["layer"] for e in entries]
        self.assertEqual((layers.count(1), layers.count(2)), (4, 1))
        self.assertEqual(meta["layer_distribution"], {"L1": 4, "L2": 1})
        self.assertIn("Historical catalogue labels only",
                      meta["historical_statistics_interpretation"]
                      ["layer_distribution"])
        union = sorted(set().union(*[set(e["clusters"]) for e in entries]))
        self.assertEqual(union, [1, 2, 3, 4, 5, 6, 8])
        self.assertEqual(meta["cluster_coverage"], union)
        self.assertEqual(meta["missing_cluster"], 7)
        topo = next(e for e in entries
                    if e["entry_id"] == "C9-2026-TOPO-001")
        self.assertEqual(topo["title"],
                         "Topological Data Analysis of Cosmic Web Structure via Persistent Homology")
        self.assertEqual((topo["score"], topo["cycles"], topo["layer"],
                          topo["clusters"], topo["file"]),
                         (0.89, 669, 1, [1, 3, 5, 6], JSON_NAME))
        qualification = topo["classification_interpretation"]
        self.assertEqual(qualification["status"],
                         "historical_unvalidated_catalogue_metadata")
        self.assertIn("not a current scientific validation tier",
                      qualification["layer"])
        self.assertIn("not calibrated", qualification["score"])
        self.assertIn("not independent experiments",
                      qualification["cycles"])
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
        self.assertIn("decreasing superlevel filtration of density contrast", readme)
        self.assertIn("gridded_scalar_density_field",
                      json.dumps(entry["methodology"]))
        self.assertIn("discrete_particle_or_galaxy_sample",
                      json.dumps(entry["methodology"]))
        self.assertNotIn("pipeline", entry["methodology"])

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
