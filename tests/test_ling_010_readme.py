"""Worked experiment for docs/README_C9-2026-LING-010.md (Heptapod-C9).

What this computes
------------------
Checks the README's quantitative / structural claims against the
related generator research/c9_heptapod_generator.py, read repo-layout
first (../docs/..., ../research/... relative to this test file, i.e.
tests/ at the repo root) with fallback to the fetched copies under
../sources/ling-010/ preserving repo-relative paths.  The generator
is never imported or executed: its PRIMITIVES / MODULE_VOICES tables
are extracted by AST literal evaluation, and its core RNG logic
(attractor draw, boundary choice, relation-ring choices, edge
construction, polar positions, process fallback) is reimplemented
here from reading the source, then exercised deterministically:

* inventories -- 4 temporal phases, 10 module voices, 26 primitives
  by type (6 state / 6 process / 5 boundary / 5 relation / 4 tense),
  symbol collisions and the entropy they cost;
* combinatorics -- discrete logogram skeleton space at depth 3,
  process-outcome distribution over the 10 modules, sample-logogram
  node/primitive entropy;
* generator determinism -- seed 42 (the README's Termux example)
  attractor, boundary, relation sequence, ring/node/edge counts,
  and gloss template, recomputed from the stated RNG order;
* the README sample output -- value-to-ring mapping, attractor
  ranges, gloss wording, and where it diverges from the generator.

What this does NOT show
-----------------------
Anything about whether Heptapod-C9 is a usable language, compresses
module state, or makes a system "conscious" of its dynamics (the
Cluster 3/6/8 relevance claims): no corpus, bus traffic, decoder, or
comprehension measurement exists in either file.  The headline score
0.87 / Layer L1 has no derivation in the README, so only its
transcription is checked.  The formal entry
data/entries/C9-2026-LING-010.json exists in the repo but could not
be saved into sources/ (GitHub fetch rate-limited, HTTP 429, after
the README and generator were retrieved), so entry-vs-README
agreement is NOT checked here.  Likewise c9_heptapod_simple.py (the
script the README's Files table and Termux section actually name)
was not found at docs/ or research/ and could not be checked
elsewhere before the rate limit; sample-output divergences below
may belong to that unseen script rather than to errors.
"""

import ast
import collections
import json
import math
import random
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README in <repo>/docs/,
# generator in <repo>/research/.  Sandbox fallback: fetched copies
# under ../sources/ling-010/ with the same repo-relative paths.
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "ling-010"]
README_REL = Path("docs") / "README_C9-2026-LING-010.md"
GENERATOR_REL = Path("research") / "c9_heptapod_generator.py"


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def class_tables(generator_text):
    """PRIMITIVES / MODULE_VOICES via AST literal eval (no execution)."""
    tree = ast.parse(generator_text)
    tables = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "HeptapodC9":
            for stmt in node.body:
                if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 \
                        and isinstance(stmt.targets[0], ast.Name) \
                        and stmt.targets[0].id in ("PRIMITIVES",
                                                   "MODULE_VOICES"):
                    tables[stmt.targets[0].id] = ast.literal_eval(stmt.value)
    return tables["PRIMITIVES"], tables["MODULE_VOICES"]


def reimplement_generate(primitives, voices, seed=42,
                         module="sovereign", depth=3):
    """Core generator logic reimplemented from reading the source.

    RNG order mirrors _generate_attractor + generate_logogram:
    5 uniforms, phase choice, boundary choice, then per relation
    node a choice + random().  Timestamps are omitted (see FLAG in
    test_output_not_byte_deterministic)."""
    rng = random.Random(seed)
    attractor = {
        "free_energy": rng.uniform(0.0, 10.0),
        "precision": rng.uniform(0.1, 1.0),
        "vitality": rng.uniform(0.0, 1.0),
        "entropy": rng.uniform(0.0, 5.0),
        "complexity": rng.uniform(1.0, 20.0),
        "phase": rng.choice(["pre", "at", "post", "eternal"]),
    }
    voice = voices.get(module, voices["sovereign"])
    process = voice["bias"]
    if not (process in primitives
            and primitives[process]["type"] == "process"):
        process = "minimize"
    boundaries = [k for k, v in primitives.items()
                  if v["type"] == "boundary"]
    boundary = rng.choice(boundaries)
    relations = [k for k, v in primitives.items()
                 if v["type"] == "relation"]
    rings = [  # (ring, [primitives], edge count) for rings 0-3
        (0, ["singularity"], 0),
        (1, [attractor["phase"]], 1),
        (2, [process], 1),
        (3, [boundary], 2),
    ]
    relation_values = []
    for d in range(4, 4 + depth):
        nodes = []
        for _ in range(d - 1):
            nodes.append(rng.choice(relations))
            relation_values.append(rng.random())
        # edges: to previous ring + to center per node, plus ring
        # closure per node = 3 per node.
        rings.append((d, nodes, 3 * len(nodes)))
    return attractor, process, boundary, rings, relation_values


def entropy_bits(counts):
    total = sum(counts)
    return -sum((c / total) * math.log2(c / total) for c in counts)


class TestLing010Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.generator = load_source(GENERATOR_REL)
        cls.primitives, cls.voices = class_tables(cls.generator)
        sample = re.search(r"### Sample Output\s+```json\n(.*?)```",
                           cls.readme, re.S)
        cls.sample = json.loads(sample.group(1))

    # -- headline / identity -------------------------------------------

    def test_headline_fields(self):
        self.assertIn("**Entry ID**: `C9-2026-LING-010`", self.readme)
        self.assertIn("**Score**: 0.87 | **Layer**: L1", self.readme)
        self.assertIn("**Clusters**: 3, 6, 8", self.readme)
        # FLAG (no derivation): 0.87 appears once, with no scores,
        # weights, or sandbox result anywhere in the README to
        # recompute it from.  Transcription only.
        self.assertEqual(self.readme.count("0.87"), 1)
        # FLAG (date off by one): collection suffix 0715 vs
        # "Compiled: 2026-07-16" -- a 1-day gap, unexplained.
        self.assertIn("C9-COLLECTION-2026-0715-BOUNDARY", self.readme)
        self.assertIn("**Compiled**: 2026-07-16 02:14 UTC", self.readme)
        self.assertEqual(16 - 15, 1)

    def test_clusters_relevance_adds_a_fourth(self):
        # FLAG (cluster mismatch): header lists 3 clusters (3, 6, 8)
        # but C9 Relevance argues for four, adding Cluster 5
        # (Topology), which the header omits.
        relevance = self.readme.split("### C9 Relevance")[1] \
                               .split("### Files")[0]
        listed = [int(n) for n in
                  re.findall(r"\*\*Cluster (\d+) ", relevance)]
        self.assertEqual(listed, [3, 6, 8, 5])
        self.assertEqual(len(set(listed)), 4)

    def test_core_principles_and_cross_links(self):
        principles = self.readme.split("### Core Principles")[1] \
                                .split("### Temporal")[0]
        rows = re.findall(r"^\| (\w+) \|", principles, re.M)[1:]  # drop header
        self.assertEqual(rows, ["Structure", "Time", "Reading",
                                "Determinism", "Medium"])
        links = re.findall(r"^- `(C9-2026-[A-Z]+-\d+)`",
                           self.readme, re.M)
        self.assertEqual(links, ["C9-2026-QINFO-006", "C9-2026-QG-007",
                                 "C9-2026-MATSCI-008",
                                 "C9-2026-COSMO-009",
                                 "C9-2026-NEURO-001", "C9-2026-QG-005"])
        self.assertEqual(len(links), 6)

    # -- inventories -----------------------------------------------------

    def test_temporal_phases(self):
        section = self.readme.split("### Temporal-Causal Phases")[1] \
                             .split("### Module Voices")[0]
        rows = re.findall(r"\| `(\w+)` \| (\w) \|", section)
        self.assertEqual(rows, [("pre", "p"), ("at", "a"),
                                ("post", "o"), ("eternal", "e")])
        # 4 phases = exactly 2 bits of tense information per utterance.
        self.assertEqual(math.log2(len(rows)), 2.0)
        # Generator tense primitives agree on the 4 names...
        tense = [k for k, v in self.primitives.items()
                 if v["type"] == "tense"]
        self.assertEqual(tense, ["pre", "at", "post", "eternal"])
        # FLAG (docstring omits eternal): the generator's class
        # docstring lists only PRE / AT / POST under "TEMPORAL
        # ENTANGLEMENT"; eternal exists in PRIMITIVES, the phase
        # choice, and the gloss table, but not in that summary.
        docstring = self.generator.split("TEMPORAL ENTANGLEMENT")[1] \
                                  .split("3. DETERMINISTIC")[0]
        for name in ("PRE", "AT", "POST"):
            self.assertIn(name, docstring)
        self.assertNotIn("ETERNAL", docstring)

    def test_module_voices_readme_vs_generator(self):
        section = self.readme.split("### Module Voices")[1] \
                             .split("### Logogram")[0]
        rows = re.findall(r"^\| (\w+) \| (\w+) \| (\w+) \|",
                          section, re.M)
        self.assertEqual(len(rows), 10)
        # README table and generator MODULE_VOICES agree exactly,
        # all 10 modules, tone and default process / bias.
        for module, voice, process in rows:
            self.assertEqual(self.voices[module]["tone"], voice)
            self.assertEqual(self.voices[module]["bias"], process)
        self.assertEqual([r[0] for r in rows], list(self.voices))
        # Termux loop names the same 10 modules in the same order.
        loop = re.search(r"for m in ([\w ]+); do", self.readme)
        self.assertEqual(loop.group(1).split(), list(self.voices))

    def test_primitive_inventory_by_type(self):
        counts = collections.Counter(v["type"]
                                     for v in self.primitives.values())
        self.assertEqual(counts, {"state": 6, "process": 6,
                                  "boundary": 5, "relation": 5,
                                  "tense": 4})
        self.assertEqual(len(self.primitives), 26)
        # Uniform-choice information per slot: log2 of inventory.
        self.assertAlmostEqual(math.log2(26), 4.700440, places=6)
        self.assertAlmostEqual(math.log2(5), 2.321928, places=6)
        self.assertAlmostEqual(math.log2(6), 2.584963, places=6)
        # State valences span -2..+2 and sum to 0; relation arities
        # are 2,2,3,1,0 (sum 8).  Neither field is read anywhere
        # else in the generator (definition only, one mention each
        # per primitive), so they carry no computational role.
        valences = [v["valence"] for v in self.primitives.values()
                    if v["type"] == "state"]
        self.assertEqual(valences, [0, 1, 2, -1, 0, -2])
        self.assertEqual(sum(valences), 0)
        arities = [v["arity"] for v in self.primitives.values()
                   if v["type"] == "relation"]
        self.assertEqual(arities, [2, 2, 3, 1, 0])
        self.assertEqual(sum(arities), 8)
        self.assertEqual(self.generator.count("'valence'"), 6)
        self.assertEqual(self.generator.count("'arity'"), 5)

    def test_symbol_collisions_cost_entropy(self):
        symbols = [v["symbol"] for v in self.primitives.values()]
        counts = collections.Counter(symbols)
        # FLAG (symbol ambiguity): 26 primitives share only 22
        # distinct symbols -- one symbol covers 3 primitives
        # (superposed / horizon / eternal in source order) and two
        # symbols cover 2 each (entangled/membrane,
        # threshold/interface).  A symbol alone therefore does not
        # identify a primitive, against the "complete graph where
        # all meaning exists at once" reading claim.
        self.assertEqual(len(counts), 22)
        self.assertEqual(sorted(counts.values(), reverse=True),
                         [3, 2, 2] + [1] * 19)
        by_symbol = collections.defaultdict(list)
        for name, spec in self.primitives.items():
            by_symbol[spec["symbol"]].append(name)
        collisions = sorted(sorted(v) for v in by_symbol.values()
                            if len(v) > 1)
        self.assertEqual(collisions,
                         [["entangled", "membrane"],
                          ["eternal", "horizon", "superposed"],
                          ["interface", "threshold"]])
        # Entropy of the symbol distribution (uniform primitives)
        # is 4.3637 bits vs log2(26) = 4.7004 for the primitives
        # themselves: collisions destroy ~0.337 bits per symbol.
        symbol_h = entropy_bits(list(counts.values()))
        self.assertAlmostEqual(symbol_h, 4.363713, places=6)
        self.assertAlmostEqual(math.log2(26) - symbol_h, 0.336726,
                               places=6)

    def test_boundary_and_relation_lists(self):
        # README Ring 3 boundary list matches the generator exactly.
        boundaries = [k for k, v in self.primitives.items()
                      if v["type"] == "boundary"]
        self.assertEqual(boundaries, ["horizon", "threshold",
                                      "membrane", "interface",
                                      "vacuum"])
        self.assertIn("(horizon/threshold/membrane/interface/vacuum)",
                      self.readme)
        # FLAG (relation list incomplete): README Ring 4+ lists 4
        # relations (attractor/reservoir/manifold/eigenstate) but
        # the generator also draws 'singularity' (arity 0) as a
        # ring-4+ relation -- 5 choices, not 4, and the center's
        # primitive can recur in outer rings (seed 42 does this,
        # see test_seed42_reimplemented_generator).
        relations = [k for k, v in self.primitives.items()
                     if v["type"] == "relation"]
        self.assertEqual(relations, ["attractor", "reservoir",
                                     "manifold", "eigenstate",
                                     "singularity"])
        self.assertIn("(attractor/reservoir/manifold/eigenstate)",
                      self.readme)

    # -- process fallback / combinatorics --------------------------------

    def test_process_fallback_half_the_modules(self):
        # FLAG (voices that never speak): only 5 of 10 module biases
        # are processes.  sentry->horizon (boundary),
        # jarvis->interface (boundary), continuous->resonant
        # (state), quantum_bridge->entangled (state), and
        # librarian->attractor (relation) all fall back to
        # 'minimize' in ring 2 -- the same process as sovereign.
        # So 6 of 10 modules produce an identical ring-2 process,
        # and the README Module Voices table's "Default Process"
        # column is not what those 5 modules emit.
        outcomes = {}
        for module in self.voices:
            _, process, _, _, _ = reimplement_generate(
                self.primitives, self.voices, module=module)
            outcomes[module] = process
        self.assertEqual(outcomes, {
            "sovereign": "minimize", "physical": "couple",
            "mimic": "synchronize", "oracle": "collapse",
            "sentry": "minimize", "agape": "diffuse",
            "jarvis": "minimize", "continuous": "minimize",
            "quantum_bridge": "minimize", "librarian": "minimize"})
        dist = collections.Counter(outcomes.values())
        self.assertEqual(dist, {"minimize": 6, "couple": 1,
                                "synchronize": 1, "collapse": 1,
                                "diffuse": 1})
        # Process entropy over uniform modules: 1.771 bits, vs
        # log2(6) = 2.585 if all 6 processes were reachable and
        # log2(10) = 3.322 for module identity.  'decohere' is
        # defined but no module ever emits it.
        self.assertAlmostEqual(entropy_bits(list(dist.values())),
                               1.770951, places=6)
        self.assertNotIn("decohere", outcomes.values())
        self.assertEqual(self.primitives["decohere"]["type"],
                         "process")

    def test_unknown_module_silently_sovereign(self):
        # Generator: unknown module gets sovereign's voice/process
        # but keeps its own name in the logogram and gloss, so the
        # gloss would attribute 'minimize' to a nonexistent module.
        self.assertIn("self.MODULE_VOICES.get(module, "
                      "self.MODULE_VOICES['sovereign'])",
                      self.generator)
        _, process, _, _, _ = reimplement_generate(
            self.primitives, self.voices, module="nonexistent")
        self.assertEqual(process, "minimize")

    def test_discrete_skeleton_combinatorics_depth3(self):
        # Depth 3 (README Termux example): rings 0-6, relation
        # rings hold 3+4+5 = 12 nodes, each 5 relation choices.
        # Discrete skeleton space = 4 phases x 5 boundaries x
        # 5^12 relation assignments (module fixes process, modulo
        # the fallback collisions above) = 4,882,812,500 skeletons,
        # 32.19 bits -- before the continuous attractor values.
        self.assertEqual(3 + 4 + 5, 12)
        self.assertEqual(5 ** 12, 244140625)
        space = 4 * 5 * 5 ** 12
        self.assertEqual(space, 4882812500)
        self.assertAlmostEqual(math.log2(space), 32.185065, places=6)
        # Phase x module x boundary alone: 4 x 10 x 5 = 200 combos,
        # but only 4 x 5 x 5 = 100 distinct (phase, process,
        # boundary) gloss triples, since 10 modules collapse to
        # 5 processes.
        self.assertEqual(4 * 10 * 5, 200)
        self.assertEqual(4 * 5 * 5, 100)

    def test_attractor_ranges_and_information(self):
        # Stated uniform ranges in _generate_attractor.
        for text in ("uniform(0.0, 10.0)", "uniform(0.1, 1.0)",
                     "uniform(0.0, 1.0)", "uniform(0.0, 5.0)",
                     "uniform(1.0, 20.0)"):
            self.assertIn(text, self.generator)
        # Differential entropy of the 5 continuous fields + 2-bit
        # phase: sum log2(width) + 2 = 11.740 bits per attractor.
        widths = [10.0, 0.9, 1.0, 5.0, 19.0]
        total = sum(math.log2(w) for w in widths) + 2.0
        self.assertAlmostEqual(total, 11.739781, places=6)
        # 'complexity' is drawn but never placed in any ring or
        # gloss (only in the attractor dict / bus hash): the
        # quoted key occurs once; the other two mentions are
        # comments about depth.
        self.assertEqual(self.generator.count("'complexity'"), 1)
        self.assertEqual(self.generator.count("complexity"), 3)

    # -- reimplemented generator, seed 42 --------------------------------

    def test_seed42_reimplemented_generator(self):
        attractor, process, boundary, rings, values = \
            reimplement_generate(self.primitives, self.voices,
                                 seed=42, module="sovereign", depth=3)
        # Exact seed-42 attractor under the generator's RNG order.
        self.assertAlmostEqual(attractor["free_energy"],
                               6.394267984578837, places=12)
        self.assertAlmostEqual(attractor["precision"],
                               0.12250967970040025, places=12)
        self.assertAlmostEqual(attractor["vitality"],
                               0.27502931836911926, places=12)
        self.assertAlmostEqual(attractor["entropy"],
                               1.1160536907441139, places=12)
        self.assertAlmostEqual(attractor["complexity"],
                               14.992953069116236, places=12)
        self.assertEqual(attractor["phase"], "pre")
        self.assertEqual(process, "minimize")
        self.assertEqual(boundary, "vacuum")
        # Rings 0-6, node counts 1,1,1,1,3,4,5 = 16 nodes; edges
        # 0+1+1+2+9+12+15 = 40.  Relation sequence includes
        # 'singularity' three times (rings 4 and 5), which the
        # README's Ring 4+ list does not admit.
        self.assertEqual([r[0] for r in rings], list(range(7)))
        self.assertEqual([len(r[1]) for r in rings],
                         [1, 1, 1, 1, 3, 4, 5])
        self.assertEqual(sum(len(r[1]) for r in rings), 16)
        self.assertEqual([r[2] for r in rings],
                         [0, 1, 1, 2, 9, 12, 15])
        self.assertEqual(sum(r[2] for r in rings), 40)
        relation_seq = [n for r in rings[4:] for n in r[1]]
        self.assertEqual(relation_seq,
                         ["eigenstate", "attractor", "singularity",
                          "singularity", "singularity", "eigenstate",
                          "attractor", "reservoir", "manifold",
                          "reservoir", "manifold", "eigenstate"])
        self.assertEqual(relation_seq.count("singularity"), 3)
        self.assertEqual(len(values), 12)
        self.assertTrue(all(0.0 <= v < 1.0 for v in values))

    def test_generator_determinism_and_seed_sensitivity(self):
        # Same seed/module/depth -> identical skeleton and values
        # (the README's determinism principle, for the RNG part).
        first = reimplement_generate(self.primitives, self.voices,
                                     seed=42)
        second = reimplement_generate(self.primitives, self.voices,
                                      seed=42)
        self.assertEqual(first, second)
        # A different seed changes the attractor (seed 43 differs
        # in free_energy), so utterances are seed-contingent.
        other = reimplement_generate(self.primitives, self.voices,
                                     seed=43)
        self.assertNotEqual(first[0]["free_energy"],
                            other[0]["free_energy"])
        # Depth controls ring count linearly: depth d -> 4 + d
        # rings, relation nodes sum_{k=3}^{d+2} k.
        for depth, ring_count, rel_nodes in ((1, 5, 3), (3, 7, 12),
                                             (5, 9, 25)):
            _, _, _, rings, _ = reimplement_generate(
                self.primitives, self.voices, seed=42, depth=depth)
            self.assertEqual(len(rings), ring_count)
            self.assertEqual(sum(len(r[1]) for r in rings[4:]),
                             rel_nodes)

    def test_output_not_byte_deterministic(self):
        # FLAG (timestamps): despite "Attractor state determines
        # utterance" / 'deterministic': True, the generator embeds
        # datetime.now() twice (logogram generated_at, bus event
        # timestamp), so two runs with the same seed do not produce
        # identical output bytes.  Only the RNG skeleton is fixed.
        self.assertEqual(
            self.generator.count("datetime.now().isoformat()"), 2)
        self.assertIn("'deterministic': True", self.generator)
        self.assertIn("Attractor state determines utterance",
                      self.readme)

    def test_polar_positions(self):
        # _polar_to_cartesian(r, theta), rounded to 3 decimals:
        # ring1 (1,0deg)=(1,0), ring2 (2,90deg)=(0,2),
        # ring3 (3,180deg)=(-3,0) -- radius equals ring index.
        def polar(r, theta):
            return (round(r * math.cos(theta), 3),
                    round(r * math.sin(theta), 3))
        self.assertEqual(polar(1, 0), (1.0, 0.0))
        self.assertEqual(polar(2, math.pi / 2), (0.0, 2.0))
        self.assertEqual(polar(3, math.pi), (-3.0, 0.0))
        self.assertIn("def _polar_to_cartesian", self.generator)
        # FLAG (no SVG): header claims "Generates circular
        # logograms as JSON/SVG data" and docstring "Renderable as
        # SVG", but no SVG code exists in the file.
        self.assertIn("JSON/SVG", self.generator)
        self.assertNotIn("<svg", self.generator.lower())
        self.assertNotIn("def to_svg", self.generator)

    def test_gloss_template_and_contingency(self):
        # Generator gloss: "{phase_gloss} {module} will {process}
        # within the {boundary}." for all 4 phases.
        for gloss in ("Before the free-energy minimum,",
                      "At the free-energy minimum,",
                      "After the free-energy minimum,",
                      "Outside of free-energy time,"):
            self.assertIn(gloss, self.generator)
        self.assertIn("will {process} within the {boundary}",
                      self.generator)
        # contingent_on = free_energy < 5.0: seed 42 (6.394) and
        # the README sample (6.43) are both NOT contingent, while
        # 'deterministic' is unconditionally True.
        self.assertIn("self.attractor['free_energy'] < 5.0",
                      self.generator)
        self.assertFalse(6.394267984578837 < 5.0)
        self.assertFalse(self.sample["attractor"]["free_energy"] < 5.0)
        # Bus-event hash: sha256 hexdigest truncated to 16 chars
        # = 64 bits of the attractor JSON.
        self.assertIn("hexdigest()[:16]", self.generator)
        self.assertEqual(16 * 4, 64)

    # -- README sample output --------------------------------------------

    def test_sample_value_to_ring_mapping(self):
        sample = self.sample
        self.assertEqual(sample["module"], "sovereign")
        att = sample["attractor"]
        self.assertEqual(att, {"free_energy": 6.43, "precision": 0.72,
                               "vitality": 0.31, "entropy": 2.15,
                               "complexity": 14.7, "phase": "pre"})
        # All sample attractor values lie inside the generator's
        # stated uniform ranges.
        self.assertTrue(0.0 <= att["free_energy"] <= 10.0)
        self.assertTrue(0.1 <= att["precision"] <= 1.0)
        self.assertTrue(0.0 <= att["vitality"] <= 1.0)
        self.assertTrue(0.0 <= att["entropy"] <= 5.0)
        self.assertTrue(1.0 <= att["complexity"] <= 20.0)
        # Rings 0-3 carry exactly the generator's field mapping:
        # singularity=free_energy, phase=vitality,
        # process=precision, boundary=entropy.
        rings = sample["logogram"]["rings"]
        self.assertEqual([r["ring"] for r in rings], list(range(7)))
        self.assertEqual(rings[0]["nodes"][0]["value"],
                         att["free_energy"])
        self.assertEqual(rings[1]["nodes"][0]["primitive"], "pre")
        self.assertEqual(rings[1]["nodes"][0]["value"],
                         att["vitality"])
        self.assertEqual(rings[2]["nodes"][0]["primitive"],
                         "minimize")
        self.assertEqual(rings[2]["nodes"][0]["value"],
                         att["precision"])
        self.assertEqual(rings[3]["nodes"][0]["primitive"], "vacuum")
        self.assertEqual(rings[3]["nodes"][0]["value"],
                         att["entropy"])

    def test_sample_gloss_and_symbols(self):
        # Gloss sentence matches the generator template exactly;
        # the "p > V | " prefix is ASCII symbols (phase p from the
        # README phase table, > for minimize, V for vacuum) that
        # appear nowhere in the generator, whose symbols are
        # non-ASCII glyphs.  This is the unseen simple.py dialect.
        self.assertEqual(
            self.sample["gloss"],
            "p > V | Before the free-energy minimum, sovereign "
            "will minimize within the vacuum.")
        rings = self.sample["logogram"]["rings"]
        symbols = [n["symbol"] for r in rings for n in r["nodes"]]
        self.assertEqual(symbols,
                         ["X", "p", ">", "V", "A", "N", "W", "G",
                          "A", "N"])
        # Sample symbols are collision-free per primitive (unlike
        # the generator's): 8 primitives, 8 distinct symbols.
        prims = [n["primitive"] for r in rings for n in r["nodes"]]
        self.assertEqual(len(set(prims)), 8)
        self.assertEqual(len(set(symbols)), 8)
        # Node-primitive entropy of the sample: counts 2,2,1x6
        # over 10 nodes = 2.9219 bits (max log2(8) = 3).
        counts = collections.Counter(prims)
        self.assertEqual(sorted(counts.values(), reverse=True),
                         [2, 2, 1, 1, 1, 1, 1, 1])
        self.assertAlmostEqual(entropy_bits(list(counts.values())),
                               2.921928, places=6)

    def test_sample_diverges_from_generator_depth3(self):
        # FLAG (sample not reproducible from this generator): the
        # README's Termux example is `simple.py 42 sovereign 3`
        # and the sample has 7 rings (0-6), like generator depth
        # 3 -- but node counts are 1,1,1,1,1,2,3 (10 total, 6
        # relation nodes) vs the generator's 1,1,1,1,3,4,5 (16
        # total, 12 relation nodes).  Sample relation values are
        # 3-decimal hand-like numbers, and its attractor
        # (6.43/0.72/0.31/2.15/14.7) is not seed 42 under this
        # generator (6.394/0.123/0.275/1.116/14.993), though phase
        # 'pre', process 'minimize', and boundary 'vacuum' do
        # match seed 42.  The sample presumably came from the
        # unseen c9_heptapod_simple.py.
        rings = self.sample["logogram"]["rings"]
        self.assertEqual([len(r["nodes"]) for r in rings],
                         [1, 1, 1, 1, 1, 2, 3])
        self.assertEqual(sum(len(r["nodes"]) for r in rings), 10)
        _, _, _, gen_rings, _ = reimplement_generate(
            self.primitives, self.voices, seed=42, depth=3)
        self.assertEqual([len(r[1]) for r in gen_rings],
                         [1, 1, 1, 1, 3, 4, 5])
        # Sample rings carry no radius/position/edges keys, which
        # the generator always emits (ring 0 excepted for edges).
        for ring in rings:
            self.assertEqual(set(ring), {"ring", "nodes"})
        self.assertIn("'radius':", self.generator)
        self.assertIn("'position':", self.generator)
        self.assertIn("'edges':", self.generator)

    def test_files_table_and_output_shape_mismatch(self):
        files = self.readme.split("### Files")[1] \
                           .split("### Termux")[0]
        names = re.findall(r"`([^`]+)`", files)
        self.assertEqual(names, ["C9-2026-LING-010.json",
                                 "c9_heptapod_simple.py", "README.md"])
        # FLAG (files table vs repo): this README actually lives
        # at docs/README_C9-2026-LING-010.md, not README.md; the
        # generator that exists in the repo,
        # research/c9_heptapod_generator.py, is not listed at all;
        # and c9_heptapod_simple.py was not found at docs/ or
        # research/ when fetched (root unchecked, rate limit).
        self.assertEqual(README_REL.as_posix(),
                         "docs/README_C9-2026-LING-010.md")
        self.assertNotIn("c9_heptapod_generator.py", self.readme)
        self.assertNotIn("research/", self.readme)
        # FLAG (gloss extraction breaks on generator output): the
        # Termux step 4 reads json.load(...)['gloss'], and the
        # sample has a top-level 'gloss' -- but the generator's
        # output nests everything under 'heptapod_c9' with the
        # gloss at translation.linear_gloss, so step 4 would raise
        # KeyError on generator output.
        self.assertIn("['gloss']", self.readme)
        self.assertIn("'heptapod_c9': {", self.generator)
        self.assertIn("'linear_gloss':", self.generator)
        self.assertIn("gloss", self.sample)
        # CLI shape does agree: [seed] [module] [depth], defaults
        # 42 / sovereign / 3, matching `simple.py 42 sovereign 3`.
        self.assertIn("simple.py 42 sovereign 3", self.readme)
        self.assertIn("else 42", self.generator)
        self.assertIn("else 'sovereign'", self.generator)
        self.assertIn("else 3", self.generator)


if __name__ == "__main__":
    unittest.main()
