"""Worked experiment for docs/C9-2026-COSMO-005_README.md.

What this computes
------------------
Checks the README's quantitative claims for internal consistency:
the header (collection C9-COLLECTION-2026-0813-COSMOLOGY, L1/L2
composite, score 0.81, PASS, clusters 3/5/6), the seven L1 anchor
scores and their stated 0.90 average, the three L2 extension scores
and their stated 0.60 average, the four sandbox-agent scores
(0.85/0.78/0.82/0.81), the 5 risks / 5 next experiments, the
2000+ halo validation suite versus the 50-halo first experiment,
the million-particle cost risk, and the cited reference years.

It also cross-checks the README against the only same-named entry
JSON in the repo (research/top5-collection/C9-2026-COSMO-005.json
plus its top-5 manifest, fetched copies in
../sources/cosmo-005-docs/; repo-layout paths docs/ and
research/top5-collection/ tried first), and against the batch-2
research/cosmo-005/ README, which reuses the same entry ID for a
different topic.

Finally it reimplements, standard library only (no NumPy, no
Ripser, no network, no randomness), the persistent-homology method
the README invokes: Vietoris-Rips filtration of small point sets
(square, 8- and 12-point circles, a filament-like open chain, two
clusters, a 6-point octahedron enclosing a void, a tetrahedron)
with exact H0/H1/H2 birth-death pairs from a GF(2) boundary-matrix
reduction over vertices, edges, triangles and tetrahedra; Betti
numbers read off the bars at a fixed scale; total persistence
(sum of lifetimes, the README's proposed complexity measure);
bottleneck stability under a small perturbation; and a toy
density-threshold (superlevel-set) filtration of two peaks joined
by a saddle.

What this does NOT show
-----------------------
Anything about the real cosmic web.  docs/ contains no code and no
data for this entry: no IllustrisTNG snapshot or API output, no
SDSS/2dF/DESI catalogue, no density field, no persistence diagram,
no DisPerSE/NEXUS filament catalogue, and no A_c values.  External
simulation/survey data would be needed to test the central claim
that total persistence measures filament complexity or extends
A_c; the README itself calls that extension "Untested" and lists
the 50-halo computation as a *next* experiment, so no measured
correlation exists to reproduce.  The toy point sets demonstrate
the mathematics only -- and they cut against two README phrases:
an open filament-like chain has exactly zero H1 persistence (H1
records loops, not filaments as such), and total persistence is
not scale-independent (it scales linearly with the point set).
The 0.81 score has no stated formula; several different
aggregations of the printed sub-scores land near it and one
natural one (mean of the L1/L2 averages, 0.75) does not, so it is
checked for agreement between tables, not reproduced.  Anchor
scores such as "IllustrisTNG Data Access 0.92 / User has active
API" are likewise asserted as printed, not verified.
"""

import itertools
import json
import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first (README under docs/, entry JSON + manifest under
# research/top5-collection/), then the sandbox fallback, which holds
# verbatim fetched copies of all three files in one directory.
_SOURCE_DIRS = [
    _HERE.parent / "docs",
    _HERE.parent / "research" / "top5-collection",
    _HERE.parent / "sources" / "cosmo-005-docs",
]
README_NAME = "C9-2026-COSMO-005_README.md"
JSON_NAME = "C9-2026-COSMO-005.json"
MANIFEST_NAME = "C9-MANIFEST-2026-0823-TOP5.json"

# docs/ on master as fetched for this audit: 134 entries, of which
# the only COSMO-005 file is the README itself and the only .json
# file is research-notes.json.  Used only to check the README's
# "Files in This Package" table against what is actually there.
DOCS_DIR_SIZE = 134
DOCS_COSMO_FILES = ["C9-2026-COSMO-005_README.md"]
DOCS_JSON_FILES = ["research-notes.json"]

# Batch-2 cross-reference (research/cosmo-005/README_cosmo_005.md,
# fetched and tested in batch 2; constants transcribed from that
# fetched copy, not re-fetched here): the same entry ID denotes a
# dark-star / pulsar-timing-array note there.
BATCH2_COSMO005 = {
    "topic": "Dark Star Remnants & PTA Gravitational-Wave Background",
    "layer": "Layer 1 (Verified)",
    "audit_score": 0.83,
    "clusters": [2, 3, 4, 7],
    "date": "2026-08-29",
}


def load_source(name):
    for directory in _SOURCE_DIRS:
        path = directory / name
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        name + " not found in: " + ", ".join(str(d) for d in _SOURCE_DIRS)
    )


def table_scores(readme, start_marker, end_marker):
    """Scores from the '| **Name** | ... | 0.96 |' rows of a section."""
    section = readme.split(start_marker)[1].split(end_marker)[0]
    return [float(s) for s in
            re.findall(r"^\| \*\*[^|]+\*\* \|[^|]+\| (\d\.\d\d) \|",
                       section, re.M)]


# --- Vietoris-Rips persistent homology (stdlib reimplementation) ------
# Filtration value of a simplex = max pairwise distance (diameter);
# vertices enter at 0.  Simplices sorted by (value, dimension, tuple)
# so faces precede cofaces at equal value.  Standard GF(2) reduction
# of the boundary matrix; only positive-persistence H0/H1/H2 bars
# kept.  Adapted from the batch-3 TOPO-001 test, extended with
# tetrahedra so H2 (voids) is computed, as this README names it.

def vr_bars(points):
    n = len(points)
    simplices = []
    for dim in range(4):
        for sim in itertools.combinations(range(n), dim + 1):
            if dim == 0:
                filt = 0.0
            else:
                filt = max(math.dist(points[a], points[b])
                           for a, b in itertools.combinations(sim, 2))
            simplices.append((filt, dim, sim))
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

    bars = {0: [], 1: [], 2: []}
    for i, (filt, dim, sim) in enumerate(simplices):
        if dim > 2:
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


def betti_at(bars, scale):
    """(beta0, beta1, beta2) of the complex at one filtration scale."""
    return tuple(
        sum(1 for birth, death in bars[dim] if birth <= scale < death)
        for dim in (0, 1, 2)
    )


def total_persistence(bars, dim=1):
    return sum(d - b for b, d in bars[dim] if math.isfinite(d))


def bottleneck(diagram_a, diagram_b):
    """Bottleneck distance for small finite diagrams (brute force).

    Points may match each other (L-infinity cost) or the diagonal
    (cost = persistence/2); exact via permutation search on the
    padded diagrams, only used on <=1-point diagrams here.
    """
    a, b = list(diagram_a), list(diagram_b)
    a_pad = a + [((x + y) / 2, (x + y) / 2) for x, y in b]
    b_pad = b + [((x + y) / 2, (x + y) / 2) for x, y in a]
    best = math.inf
    for perm in itertools.permutations(range(len(b_pad))):
        cost = max(
            (max(abs(a_pad[i][0] - b_pad[perm[i]][0]),
                 abs(a_pad[i][1] - b_pad[perm[i]][1]))
             for i in range(len(a_pad))),
            default=0.0,
        )
        best = min(best, cost)
    return best


def graph_h0_bars(values, edges):
    """Superlevel-set H0 bars of a graph with node (density) values.

    Nodes enter in decreasing value order (peaks first); elder rule:
    the component born at the higher peak survives a merge.  Bars are
    (birth_value, death_value) in the original units.
    """
    order = sorted(range(len(values)), key=lambda i: -values[i])
    parent, birth, active, bars = {}, {}, set(), []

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
            elder, younger = (ra, rb) if birth[ra] >= birth[rb] \
                else (rb, ra)
            if birth[younger] != values[node]:
                bars.append((birth[younger], values[node]))
            parent[younger] = elder
    for root in {find(i) for i in active}:
        bars.append((birth[root], math.inf))
    return sorted(bars, key=lambda bar: -bar[0])


CIRCLE8 = [(math.cos(2 * math.pi * k / 8), math.sin(2 * math.pi * k / 8))
           for k in range(8)]
CIRCLE12 = [(math.cos(2 * math.pi * k / 12), math.sin(2 * math.pi * k / 12))
            for k in range(12)]
SQUARE = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
CHAIN = [(float(i), 0.05 if i % 2 else -0.05) for i in range(8)]
TWO_CLUSTERS = [(0.0, 0.0), (0.1, 0.0), (0.0, 0.1),
                (5.0, 0.0), (5.1, 0.0), (5.0, 0.1)]
OCTAHEDRON = [(1, 0, 0), (-1, 0, 0), (0, 1, 0),
              (0, -1, 0), (0, 0, 1), (0, 0, -1)]
TETRAHEDRON = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]


class TestReadmeInternalConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_NAME)
        cls.entry = json.loads(load_source(JSON_NAME))
        cls.manifest = json.loads(load_source(MANIFEST_NAME))

    def test_header_collection_layer_score_clusters(self):
        self.assertIn("Persistent Homology of Cosmic Web Filaments",
                      self.readme)
        self.assertIn("**Collection:** C9-COLLECTION-2026-0813-COSMOLOGY",
                      self.readme)
        self.assertIn("**Layer:** L1/L2 (Composite)", self.readme)
        self.assertIn("**Assembly Index Score:** 0.81", self.readme)
        self.assertIn("**Sandbox Verdict:** PASS", self.readme)
        self.assertIn("3 (Quantum Information & Complexity), "
                      "5 (Topological Systems), "
                      "6 (Neuromorphic Computing)", self.readme)
        # The connection section repeats the same three clusters.
        for name in ("Cluster 5 (Topological Systems)",
                     "Cluster 3 (Quantum Information & Complexity)",
                     "Cluster 6 (Neuromorphic Computing)"):
            self.assertIn(name, self.readme)
        self.assertIn("AutoBaby v2 autonomous research "
                      "(nemicron-550 / llama3.2:1b)", self.readme)

    def test_l1_anchor_average_reproduces(self):
        scores = table_scores(self.readme, "## Empirical Anchors (L1)",
                              "**Average L1 Score:**")
        self.assertEqual(scores,
                         [0.96, 0.95, 0.88, 0.87, 0.85, 0.84, 0.92])
        self.assertIn("**Average L1 Score:** 0.90", self.readme)
        # True mean 6.27/7 = 0.895714..., which rounds to the stated
        # 0.90 -- this average reproduces.
        self.assertAlmostEqual(sum(scores), 6.27, places=12)
        self.assertAlmostEqual(sum(scores) / 7, 0.8957142857142857,
                               places=12)
        self.assertEqual(round(sum(scores) / 7, 2), 0.90)
        self.assertEqual(self.readme.count("PROVEN (L1)"), 7)
        # FLAG: no anchor score has stated components or a rubric --
        # e.g. "IllustrisTNG Data Access 0.92" rests on "User has
        # active API + validation suite for 2000+ halos", which
        # nothing in docs/ substantiates.  Asserted as printed.
        self.assertIn("User has active API + validation suite for "
                      "2000+ halos", self.readme)

    def test_l2_extension_average_reproduces(self):
        scores = table_scores(self.readme, "## Speculative Extensions (L2)",
                              "**Average L2 Score:**")
        self.assertEqual(scores, [0.68, 0.61, 0.52])
        self.assertIn("**Average L2 Score:** 0.60", self.readme)
        # True mean 1.81/3 = 0.60333..., rounds to the stated 0.60.
        self.assertAlmostEqual(sum(scores), 1.81, places=12)
        self.assertAlmostEqual(sum(scores) / 3, 0.6033333333333334,
                               places=12)
        self.assertEqual(round(sum(scores) / 3, 2), 0.60)
        # Scores descend with the honesty of the status labels, and
        # the central A_c extension is explicitly untested.
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertIn("Untested but mathematically natural", self.readme)
        self.assertIn("No Evidence", self.readme)
        self.assertLess(max(scores), 0.84)  # below every L1 anchor

    def test_sandbox_scores_and_overall_081_ambiguity(self):
        section = self.readme.split("## Sandbox Results")[1] \
            .split("**Consensus:**")[0]
        scores = [float(s) for s in
                  re.findall(r"\| \**(\d\.\d\d)\** \|", section)]
        self.assertEqual(scores, [0.85, 0.78, 0.82, 0.81])
        self.assertEqual(section.count("PASS"), 4)
        self.assertIn("**Consensus:** High (all agents agree",
                      self.readme)
        self.assertAlmostEqual(max(scores) - min(scores), 0.07, places=12)
        # FLAG (0.81 not uniquely reproduced): the header score
        # equals the SYNTHESIZER row (0.81) exactly, and the mean of
        # all ten L1+L2 sub-scores is 8.08/10 = 0.808 -> 0.81, but
        # the sandbox mean is 3.26/4 = 0.815 exactly (0.82 under
        # round-half-up; Python's float round gives 0.81), and the
        # natural composite mean of the layer averages is
        # (0.895714 + 0.603333)/2 = 0.749524 -> 0.75, not 0.81.
        # No aggregation formula is stated, so which route produced
        # 0.81 cannot be determined from the README.
        self.assertAlmostEqual(sum(scores) / 4, 0.815, places=12)
        self.assertAlmostEqual((6.27 + 1.81) / 10, 0.808, places=12)
        self.assertEqual(round((6.27 + 1.81) / 10, 2), 0.81)
        layer_mean = (6.27 / 7 + 1.81 / 3) / 2
        self.assertAlmostEqual(layer_mean, 0.7495238095238095, places=12)
        self.assertEqual(round(layer_mean, 2), 0.75)
        self.assertNotIn("weighted", self.readme.lower())

    def test_files_table_vs_docs_directory(self):
        # FLAG (referenced file absent): the Files table lists
        # C9-2026-COSMO-005.json as the "Canonical entry" in this
        # package, but docs/ (134 entries on master) contains no
        # such file -- the README is its only COSMO-005 file and
        # research-notes.json its only JSON.  The same-named JSON
        # lives in research/top5-collection/ instead (next test),
        # and is about a different topic.
        self.assertIn("| `C9-2026-COSMO-005.json` | Canonical entry |",
                      self.readme)
        self.assertIn("| `C9-2026-COSMO-005_README.md` | This file |",
                      self.readme)
        self.assertEqual(DOCS_COSMO_FILES, [README_NAME])
        self.assertNotIn(JSON_NAME, DOCS_COSMO_FILES)
        self.assertEqual(DOCS_JSON_FILES, ["research-notes.json"])
        self.assertEqual(DOCS_DIR_SIZE, 134)

    def test_canonical_json_is_a_different_entry(self):
        # FLAG (major cross-reference mismatch): the only
        # C9-2026-COSMO-005.json in the repo is not the canonical
        # form of this README.  Every headline field disagrees:
        # title (A_c phase-transition order parameter, no mention
        # of persistent homology in the title), score 0.93 vs 0.81,
        # layer 1 vs L1/L2 composite, clusters [1,3,4,5] vs [3,5,6],
        # collection without the 0813 date stamp, and 532 research
        # cycles vs this README's "~15+ boots over 3 days".
        self.assertEqual(self.entry["entry_id"], "C9-2026-COSMO-005")
        self.assertEqual(
            self.entry["title"],
            "Cosmological Assembly Index Detection in Dark Matter "
            "Halos: A_c as Phase-Transition Order Parameter")
        self.assertNotIn("Persistent Homology", self.entry["title"])
        self.assertEqual(self.entry["assembly_score"], 0.93)
        self.assertEqual(self.entry["layer"], 1)
        self.assertEqual(self.entry["clusters"], [1, 3, 4, 5])
        self.assertEqual(self.entry["collection"],
                         "C9-COLLECTION-2026-COSMOLOGY")
        self.assertEqual(self.entry["source"]["cycles"], 532)
        self.assertIn("~15+ boots over 3 days", self.readme)
        self.assertAlmostEqual(0.93 - 0.81, 0.12, places=12)
        # The JSON does cross-link the actual persistent-homology
        # entry, TOPO-001 -- i.e. this README's topic is TOPO-001's
        # topic, filed under COSMO-005's ID in docs/.
        targets = [x["target"] for x in self.entry["cross_cluster_links"]]
        self.assertIn("C9-2026-TOPO-001", targets)
        topo_link = next(x for x in self.entry["cross_cluster_links"]
                         if x["target"] == "C9-2026-TOPO-001")
        self.assertIn("Persistent homology of halo neighborhoods",
                      topo_link["relation"])

    def test_manifest_agrees_with_json_not_readme(self):
        entries = self.manifest["entries"]
        cosmo = next(e for e in entries
                     if e["entry_id"] == "C9-2026-COSMO-005")
        self.assertEqual((cosmo["score"], cosmo["layer"],
                          cosmo["clusters"], cosmo["cycles"],
                          cosmo["file"]),
                         (0.93, 1, [1, 3, 4, 5], 532, JSON_NAME))
        topo = next(e for e in entries
                    if e["entry_id"] == "C9-2026-TOPO-001")
        self.assertEqual(
            topo["title"],
            "Topological Data Analysis of Cosmic Web Filaments via "
            "Persistent Homology")
        self.assertEqual((topo["score"], topo["clusters"]),
                         (0.89, [1, 3, 5, 6]))
        # Manifest arithmetic itself is consistent (checked in full
        # in batch 3); COSMO-005 is its highest-scored entry, while
        # this README's 0.81 sits below four of the five.
        self.assertEqual(sum(e["cycles"] for e in entries), 2860)
        self.assertAlmostEqual(
            sum(e["score"] for e in entries) / 5, 0.856, places=12)
        scores = sorted((e["score"] for e in entries), reverse=True)
        self.assertEqual(scores, [0.93, 0.91, 0.89, 0.84, 0.71])
        self.assertEqual(sum(1 for s in scores if s > 0.81), 4)

    def test_entry_id_collision_with_batch2_cosmo005(self):
        # FLAG (ID collision): research/cosmo-005/ (batch 2) uses
        # C9-2026-COSMO-005 for dark-star remnants / PTA background,
        # Layer 1, audit score 0.83, clusters [2,3,4,7], dated
        # 2026-08-29 -- a third distinct entry under one ID, after
        # this docs/ README (0.81, L1/L2, [3,5,6]) and the top-5
        # JSON (0.93, L1, [1,3,4,5]).  No file mentions the others.
        self.assertNotEqual(BATCH2_COSMO005["audit_score"], 0.81)
        self.assertNotEqual(BATCH2_COSMO005["audit_score"],
                            self.entry["assembly_score"])
        self.assertNotEqual(BATCH2_COSMO005["clusters"], [3, 5, 6])
        self.assertNotEqual(BATCH2_COSMO005["clusters"],
                            self.entry["clusters"])
        self.assertNotIn("Dark Star", self.readme)
        self.assertNotIn("dark star", json.dumps(self.entry).lower())
        # Only cluster 3 is common to all three uses of the ID.
        common = set([3, 5, 6]) & set(self.entry["clusters"]) \
            & set(BATCH2_COSMO005["clusters"])
        self.assertEqual(common, {3})

    def test_risks_experiments_and_halo_counts(self):
        risks = self.readme.split("### Key Risks Identified")[1] \
            .split("### Recommended Next Experiments")[0]
        self.assertEqual(len(re.findall(r"^[1-5]\. \*\*", risks, re.M)), 5)
        experiments = self.readme.split(
            "### Recommended Next Experiments")[1].split("---")[0]
        self.assertEqual(
            len(re.findall(r"^[1-5]\. ", experiments, re.M)), 5)
        # FLAG (scope mismatch, as in TOPO-001): the L1 anchor
        # claims a validation suite for "2000+ halos", but the
        # first recommended experiment computes diagrams for 50
        # quiescent halos -- a factor of >=40 smaller, and still in
        # the future, so no diagram has been computed yet either
        # way.  Neither number is derived; both asserted as printed.
        self.assertIn("validation suite for 2000+ halos", self.readme)
        self.assertIn("Compute persistence diagrams for 50 quiescent "
                      "halos from TNG100-1 snapshot 99", self.readme)
        self.assertGreaterEqual(2000 / 50, 40)
        self.assertIn("can be validated against IllustrisTNG",
                      self.readme)
        # No measured persistence/A_c correlation appears anywhere.
        self.assertIsNone(re.search(r"r\s*=\s*0\.\d", self.readme))
        self.assertIn("Test whether total persistence correlates with "
                      "existing A_c shell metrics", self.readme)

    def test_million_particle_cost_vs_tractable_claim(self):
        self.assertIn("computationally tractable", self.readme)
        self.assertIn("Persistent homology for million-particle halos "
                      "is expensive", self.readme)
        # Full Vietoris-Rips on n = 10^6 points has ~5e11 edges and
        # ~1.67e17 triangles before any reduction -- the risk line
        # is the accurate one; "tractable" needs the unstated
        # subsampling / cubical-grid construction to hold.
        n = 10 ** 6
        self.assertEqual(n * (n - 1) // 2, 499_999_500_000)
        self.assertEqual(n * (n - 1) * (n - 2) // 6,
                         166_666_166_667_000_000)
        # FLAG: the README never says which complex (Vietoris-Rips,
        # alpha, cubical on a density grid) or which filtration
        # (distance, density threshold) it means, although the CT
        # analogy says "density threshold" and DisPerSE/NEXUS are
        # density-field methods.  The constructions give different
        # diagrams (see chain and superlevel tests below).
        for term in ("Vietoris", "alpha-complex", "cubical",
                     "sublevel", "superlevel"):
            self.assertNotIn(term, self.readme)
        self.assertIn("as the density threshold changes", self.readme)

    def test_references_are_inline_only(self):
        years = [int(y) for y in
                 re.findall(r"\((\d{4})\)", self.readme)]
        self.assertEqual(years,
                         [2002, 2009, 2011, 2019, 2022, 2013, 2020])
        for cite in ("Edelsbrunner et al. (2002)", "Carlsson (2009)",
                     "Sousbie et al. (2011)", "Pranav et al. (2019)",
                     "Bermejo et al. (2022)", "Park et al. (2013)",
                     "Kim et al. (2020)"):
            self.assertIn(cite, self.readme)
        # FLAG: seven citations, no bibliography, no titles, no
        # DOIs/arXiv IDs -- the "PROVEN (L1)" anchors cannot be
        # traced to specific papers from this README alone.  The
        # DisPerSE and NEXUS anchors cite no paper at all.
        self.assertNotIn("doi", self.readme.lower())
        self.assertNotIn("arxiv", self.readme.lower())
        self.assertNotIn("## References", self.readme)
        self.assertIn("Morse-theory based filament extraction",
                      self.readme)

    def test_discovery_notes_and_dates(self):
        self.assertIn("**Module:** c9_autobaby_v2", self.readme)
        self.assertIn("**Backend:** nemicron-550 fallback / "
                      "llama3.2:1b routing", self.readme)
        self.assertIn("Previously stuck in loop; now rotated to "
                      "sonoluminescence research", self.readme)
        self.assertIn("Formalized by Cloud-9 Assembly Framework "
                      "v2026.08.14", self.readme)
        # Collection stamp 0813 -> formalized 08.14 is one day; the
        # top-5 JSON/manifest formalization (2026-08-23) is 9 days
        # after that, and the batch-2 reuse of the ID 15 days after.
        self.assertEqual(
            (date(2026, 8, 14) - date(2026, 8, 13)).days, 1)
        self.assertEqual(
            (date(2026, 8, 23) - date(2026, 8, 14)).days, 9)
        self.assertEqual(
            (date(2026, 8, 29) - date(2026, 8, 14)).days, 15)
        # "~15+ boots over 3 days" is >=5 boots/day, versus the
        # JSON's 532 cycles over 2026-06-15..2026-08-23 (69 days).
        self.assertGreaterEqual(15 / 3, 5)
        span = (date(2026, 8, 23) - date(2026, 6, 15)).days
        self.assertEqual(span, 69)
        self.assertAlmostEqual(532 / 70, 7.6, places=12)

    def test_encoding_is_double_encoded_mojibake(self):
        # FLAG (encoding): the fetched file (5,693 bytes, matching
        # the docs/ listing size) is double-encoded UTF-8 -- every
        # em dash and beta subscript renders as mojibake, so the
        # Betti-number line the thesis rests on is unreadable as
        # stored.  Asserted at its true current state; fixing the
        # encoding upstream will (correctly) fail this test.
        self.assertIn("\u00e2\u0080\u0094", self.readme)  # em dash
        self.assertIn("\u00ce\u00b2", self.readme)      # beta
        self.assertNotIn("\u2014", self.readme)
        self.assertNotIn("\u03b2", self.readme)
        self.assertGreater(self.readme.count("\u00e2"), 10)


class TestPersistentHomologyToy(unittest.TestCase):
    def test_square_loop_bar_and_betti_numbers(self):
        bars = vr_bars(SQUARE)
        # H1 loop born when the 4th side closes (1.0), filled by
        # the diagonal triangles at sqrt(2).
        self.assertEqual(len(bars[1]), 1)
        birth, death = bars[1][0]
        self.assertAlmostEqual(birth, 1.0, places=12)
        self.assertAlmostEqual(death, math.sqrt(2), places=12)
        self.assertAlmostEqual(total_persistence(bars),
                               0.4142135623730951, places=12)
        # Betti numbers across scales: 4 components -> 1 component
        # + 1 loop -> 1 component.  This birth/death tracking is
        # the README's core mechanism, in miniature.
        self.assertEqual(betti_at(bars, 0.5), (4, 0, 0))
        self.assertEqual(betti_at(bars, 1.0), (1, 1, 0))
        self.assertEqual(betti_at(bars, 1.5), (1, 0, 0))

    def test_circle_total_persistence_is_sampling_dependent(self):
        bars8, bars12 = vr_bars(CIRCLE8), vr_bars(CIRCLE12)
        self.assertEqual(len(bars8[1]), 1)
        self.assertAlmostEqual(bars8[1][0][0], 2 * math.sin(math.pi / 8),
                               places=9)
        self.assertAlmostEqual(bars8[1][0][1], 2 * math.cos(math.pi / 8),
                               places=9)
        self.assertAlmostEqual(total_persistence(bars8),
                               1.082392200292394, places=9)
        self.assertAlmostEqual(total_persistence(bars12),
                               1.2144127173638353, places=9)
        # FLAG (measure caveat): the same unit circle sampled with
        # 12 points instead of 8 gains 12% total persistence
        # (1.2144 vs 1.0824).  Total persistence as an A_c-style
        # complexity score therefore needs a sampling-density
        # normalisation the README never mentions -- halo particle
        # counts vary far more than 8 vs 12.
        self.assertAlmostEqual(
            total_persistence(bars12) / total_persistence(bars8),
            1.121971, places=6)

    def test_filament_chain_has_zero_h1_persistence(self):
        bars = vr_bars(CHAIN)
        spacing = math.sqrt(1.0 ** 2 + 0.1 ** 2)
        finite_h0 = sorted(d for b, d in bars[0] if math.isfinite(d))
        self.assertEqual(len(finite_h0), 7)
        for death in finite_h0:
            self.assertAlmostEqual(death, spacing, places=9)
        self.assertEqual(betti_at(bars, spacing), (1, 0, 0))
        # FLAG (method/claim mismatch): an open filament-like chain
        # -- the structure this entry wants to measure -- has NO
        # H1 bar; total H1 persistence is exactly 0, while a ring
        # scores 1.0824.  Point-cloud H1 records loops enclosing
        # underdense regions, not filaments; filament persistence
        # needs the density-field construction (superlevel sets /
        # DisPerSE ridges), which the README invokes by analogy
        # but never specifies.
        self.assertEqual(bars[1], [])
        self.assertEqual(total_persistence(bars), 0.0)
        self.assertGreater(total_persistence(vr_bars(CIRCLE8)), 1.0)

    def test_octahedron_void_h2_bar(self):
        bars = vr_bars(OCTAHEDRON)
        # Six points on the unit sphere: the enclosed void (H2) is
        # born at sqrt(2) (adjacent-vertex distance) and filled at
        # 2.0 (antipodal distance): persistence 2 - sqrt(2).
        self.assertEqual(len(bars[2]), 1)
        birth, death = bars[2][0]
        self.assertAlmostEqual(birth, math.sqrt(2), places=12)
        self.assertAlmostEqual(death, 2.0, places=12)
        self.assertAlmostEqual(total_persistence(bars, dim=2),
                               0.5857864376269049, places=12)
        self.assertEqual(bars[1], [])
        self.assertEqual(betti_at(bars, 1.5), (1, 0, 1))
        self.assertEqual(betti_at(bars, 2.5), (1, 0, 0))
        # A tetrahedron (solid, no enclosed void) has no H2 bar:
        # beta2 really does distinguish void from solid here.
        self.assertEqual(vr_bars(TETRAHEDRON)[2], [])
        self.assertEqual(betti_at(vr_bars(TETRAHEDRON), 3.0), (1, 0, 0))

    def test_two_clusters_long_h0_bar(self):
        bars = vr_bars(TWO_CLUSTERS)
        finite = sorted(d for b, d in bars[0] if math.isfinite(d))
        # Four within-cluster merges at 0.1, one between-cluster
        # merge at the 4.9 gap: beta0 goes 6 -> 2 -> 1, the toy
        # analogue of connectivity across scales.
        self.assertEqual(len(finite), 5)
        for death in finite[:4]:
            self.assertAlmostEqual(death, 0.1, places=9)
        self.assertAlmostEqual(finite[4], 4.9, places=9)
        self.assertEqual(betti_at(bars, 0.05), (6, 0, 0))
        self.assertEqual(betti_at(bars, 1.0), (2, 0, 0))
        self.assertEqual(betti_at(bars, 5.0), (1, 0, 0))
        self.assertEqual(bars[1], [])

    def test_total_persistence_is_not_scale_independent(self):
        # FLAG (claim vs arithmetic): the thesis calls persistent
        # homology a "scale-independent measure", but total
        # persistence -- the README's own proposed complexity
        # score -- scales linearly with the point set: the same
        # square at side s has total H1 persistence s*(sqrt(2)-1).
        # Only a normalised quantity (e.g. persistence / diameter)
        # is scale-independent; the README states no normalisation.
        totals = []
        for s in (1.0, 2.0, 3.0, 4.0, 5.0):
            square = [(s * x, s * y) for x, y in SQUARE]
            totals.append(total_persistence(vr_bars(square)))
        for s, total in zip((1.0, 2.0, 3.0, 4.0, 5.0), totals):
            self.assertAlmostEqual(total, s * (math.sqrt(2) - 1),
                                   places=9)
        self.assertAlmostEqual(totals[-1] / totals[0], 5.0, places=9)
        normalised = [t / (s * math.sqrt(2))
                      for s, t in zip((1.0, 2.0, 3.0, 4.0, 5.0), totals)]
        for value in normalised:
            self.assertAlmostEqual(value, 1 - 1 / math.sqrt(2),
                                   places=9)
        readme = load_source(README_NAME)
        self.assertIn("scale-independent measure", readme)
        self.assertIn("Total persistence (sum of lifetimes)", readme)

    def test_density_superlevel_peaks_and_saddle(self):
        # Two density peaks (10, 9) joined by a saddle (2): the toy
        # analogue of two halos joined by a filament, under the
        # density-threshold filtration the CT analogy describes.
        bars = graph_h0_bars([10.0, 2.0, 9.0], [(0, 1), (1, 2)])
        self.assertEqual(bars, [(10.0, math.inf), (9.0, 2.0)])
        # Younger peak's persistence is 9 - 2 = 7 density units;
        # above threshold 2 there are 2 components, at/below it 1.
        self.assertEqual(bars[1][0] - bars[1][1], 7.0)
        for threshold, components in ((9.5, 1), (5.0, 2), (2.0, 1)):
            alive = sum(1 for b, d in bars if b >= threshold > d
                        or (math.isinf(d) and b >= threshold))
            self.assertEqual(alive, components)
        # Smoothing [10,2,9] -> [6,7,5.5] makes the saddle the
        # maximum and erases the peak persistence entirely -- the
        # kernel/scale choice really does move diagram features,
        # which is why DisPerSE-vs-NEXUS catalogues differ (risk 3).
        smoothed = [(10.0 + 2.0) / 2, (10.0 + 2.0 + 9.0) / 3,
                    (2.0 + 9.0) / 2]
        self.assertEqual(smoothed, [6.0, 7.0, 5.5])
        self.assertEqual(graph_h0_bars(smoothed, [(0, 1), (1, 2)]),
                         [(7.0, math.inf)])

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
        # Stability in miniature: a <=~0.014 perturbation of the
        # points moves the H1 diagram by ~0.0132 in bottleneck
        # distance -- the mathematical rigour the README cites is
        # real, even though the A_c application is untested.
        dist = bottleneck(diagram_a, diagram_b)
        self.assertAlmostEqual(dist, 0.0131567624737755, places=9)
        self.assertLess(dist, 0.02)
        self.assertAlmostEqual(bottleneck(diagram_a, diagram_a), 0.0,
                               places=12)
        # Against the empty diagram (the filament chain), the cost
        # is half the ring's persistence.
        self.assertAlmostEqual(bottleneck(diagram_a, []),
                               1.082392200292394 / 2, places=9)


if __name__ == "__main__":
    unittest.main()
