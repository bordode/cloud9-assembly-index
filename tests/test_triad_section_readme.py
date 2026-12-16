"""Worked experiment for docs/README_TRIAD_SECTION.md.

What this computes
------------------
Checks every quantitative / structural claim in the 2026 Triad section
("Nonreciprocity as Assembly Engine": tunable 1D anyons, acoustic time
crystals, eta-prime mesic nucleus), read repo-layout first
(../docs/README_TRIAD_SECTION.md relative to this test file, i.e.
tests/ at the repo root) with fallback to the fetched copy under
../sources/triad-section/docs/README_TRIAD_SECTION.md:

* the triad table itself -- 3 discoveries, institutions, broken
  rules, the three assembly-metric formulas, the three Cloud-9 IDs
  and their two distinct link targets;
* score / parameter arithmetic from the only stated numbers in the
  file (eta = 0.3, sigma_t = 0.15, eta = 0.5, A_t = 2.1,
  m_observed = 898, m_bare = 5, I_anomaly = 0.85), including what
  A_t = complexity x eta x efficiency implies for the unstated
  factors and what A_m = (m_obs - m_bare)/Lambda_QCD x I_anomaly
  gives conditionally on an assumed Lambda_QCD (none is stated);
* clearly-labelled toy dynamics built on those stated etas, because
  the README defines no model of its own: a two-node nonreciprocal
  coupling matrix (eigenvalues, exceptional point at eta = 1), a
  Newton's-third-law force imbalance, an overdamped rotational
  (nonreciprocal) drift with its steady-state entropy-production
  rate, and anyon exchange phases exp(i*pi*alpha) with
  sigma_t = d(alpha)/d(g_1D) read as a plain derivative;
* the Computational Implementation code block, parsed with ast:
  which names are imported, which are used, and which are neither
  imported nor defined (so the snippet cannot run as printed);
* the Validation Pipeline table -- 7 numbered tests, their statuses;
* text encoding: the fetched file is double-encoded (mojibake), and
  a latin-1 -> utf-8 repair recovers the intended Greek symbols.

What this does NOT show
-----------------------
Anything about whether the three 2026 discoveries happened, whether
nonreciprocity is an "assembly engine", or whether complexity
requires causal closure / broken symmetries.  The README cites no
paper, author, date, journal, or measurement for any of the three
discoveries, gives no units for 898 / 5, no value for Lambda_QCD,
complexity, efficiency, J_anyon, J_tc, A_anyon, A_mass, or
A_vacuum, and defines neither eta, A_c, causal closure, nor the
imported module's functions -- so A_c_total cannot be recomputed
from the file at all, and the toy dynamics here test only the
arithmetic of standard models fed the README's eta values, not the
README's thesis.  All seven validation tests are marked Planned,
so by the file's own pipeline nothing has been validated yet.  The
two linked validation-entry files do not exist at the linked paths
in the live repo (checked 2026-12-16: no docs/terrestrial-validation/
directory in the docs/ listing, and fetching the linked path
failed), so the ANYON / TIME / ETAPRIME entries behind the IDs
cannot be cross-checked; the imported
src.physics_bridges.nonreciprocity_module could not be checked in
that fetch round (GitHub API rate limit, HTTP 429) and its existence
is therefore NOT asserted either way here.
"""

import ast
import cmath
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README in <repo>/docs/.
# Sandbox fallback: fetched copy under ../sources/triad-section/ with
# the same repo-relative path.
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "triad-section"]
README_REL = Path("docs") / "README_TRIAD_SECTION.md"


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def source_exists(rel):
    return any((root / rel).is_file() for root in _CANDIDATE_ROOTS)


class TestTriadSectionReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        # Latin-1 -> UTF-8 repair of the double-encoded file; used
        # only to state the intended symbols (see encoding test).
        cls.repaired = cls.readme.encode("latin-1").decode("utf-8")
        cls.code = cls.readme.split("```python")[1].split("```")[0]
        cls.tree = ast.parse(cls.code)

    # -- triad table ----------------------------------------------------

    def test_triad_table_rows(self):
        self.assertIn("## The 2026 Triad: Nonreciprocity as Assembly "
                      "Engine", self.readme)
        self.assertIn("Three 2026 experimental discoveries validate "
                      "this thesis", self.readme)
        for row in ("**Tunable 1D Anyons** | OIST / Oklahoma | "
                    "Boson/fermion dichotomy",
                    "**Acoustic Time Crystals** | NYU | Newton's "
                    "Third Law",
                    "Mesic Nucleus** | RIKEN / GSI | Mass as "
                    "fundamental property"):
            self.assertIn(row, self.readme)
        # Exactly three data rows carry a Cloud-9 ID link.
        ids = re.findall(r"\[(C9-2026-[A-Z]+-001)\]", self.readme)
        self.assertEqual(ids, ["C9-2026-ANYON-001", "C9-2026-TIME-001",
                               "C9-2026-ETAPRIME-001"])

    def test_metric_formulas_as_printed(self):
        # Formulas checked on the repaired text (the file itself is
        # mojibake; see test_double_encoded_text).
        self.assertIn("`σ_t = dα/d(g_1D)`", self.repaired)
        self.assertIn("`A_t = complexity × η × efficiency`",
                      self.repaired)
        self.assertIn("`A_m = (m_obs − m_bare)/Λ_QCD × I_anomaly`",
                      self.repaired)
        # FLAG (undefined symbols): none of alpha, g_1D, complexity,
        # efficiency, Lambda_QCD, I_anomaly, or eta is defined or
        # given a value/range/unit anywhere in the section; the
        # only values appear later, inside the code snippet.
        for token in ("Λ_QCD =", "complexity =", "efficiency =",
                      "g_1D =", "α ="):
            self.assertNotIn(token, self.repaired)

    def test_link_targets_missing_and_double_prefixed(self):
        targets = re.findall(r"\(docs/terrestrial-validation/([^)]+)\)",
                             self.readme)
        self.assertEqual(targets, ["C9_2026_validation_entries.md",
                                   "C9_2026_validation_entries.md",
                                   "C9_2026_ETAPRIME_001.md"])
        # FLAG (broken links, two ways): (1) the README already
        # lives in docs/, so a relative link "docs/..." resolves to
        # docs/docs/terrestrial-validation/...; (2) neither file
        # exists at the repo-root reading docs/terrestrial-
        # validation/... either -- verified against the live repo
        # 2026-12-16 (no terrestrial-validation directory under
        # docs/; fetch of the linked path failed).  Asserted as
        # absence under both candidate roots so this test fails
        # loudly if/when the files are added and it needs updating.
        for name in set(targets):
            self.assertFalse(source_exists(
                Path("docs") / "terrestrial-validation" / name), name)
            self.assertFalse(source_exists(
                Path("docs") / "docs" / "terrestrial-validation" / name),
                name)
        # ANYON and TIME share one target file; ETAPRIME has its own.
        self.assertEqual(len(set(targets)), 2)

    def test_no_citations_for_discoveries(self):
        # FLAG (unverifiable "discoveries"): no author, journal,
        # DOI, arXiv id, URL, or date more specific than the year
        # 2026 (in the title / IDs) supports any of the three rows.
        self.assertNotIn("http", self.readme)
        self.assertNotIn("doi", self.readme.lower())
        self.assertNotIn("arxiv", self.readme.lower())
        self.assertEqual(re.findall(r"20\d\d-\d\d-\d\d", self.readme),
                         [])
        # Institutions are bare names: 3 rows, 5 institution tokens.
        for inst in ("OIST", "Oklahoma", "NYU", "RIKEN", "GSI"):
            self.assertIn(inst, self.readme)

    def test_biological_claim_has_no_triad_member(self):
        self.assertIn("across quantum, classical, and biological "
                      "systems", self.readme)
        # FLAG (scope mismatch): the triad itself is anyons
        # (quantum), acoustic time crystals (classical), and a
        # mesic nucleus (nuclear) -- no biological system is in the
        # table.  Biology appears only as pipeline item [7]
        # (KaiC circadian), marked Planned.
        triad = self.readme.split("**Unifying Principle:**")[0]
        self.assertNotIn("biolog", triad.split("systems.")[1].lower())
        self.assertIn("Biological circadian extension", self.readme)
        self.assertIn("KaiC cyanobacterial clock modeling",
                      self.readme)

    # -- stated parameter arithmetic -------------------------------------

    def test_stated_parameters_transcribed(self):
        self.assertIn("eta=0.3, sigma_t=0.15", self.readme)
        self.assertIn("eta=0.5, A_t=2.1", self.readme)
        self.assertIn("'m_observed': 898, 'm_bare': 5, "
                      "'I_anomaly': 0.85", self.readme)
        # Eta comparison arithmetic (the two etas are the only
        # nonreciprocity strengths stated anywhere in the file).
        self.assertAlmostEqual((0.3 + 0.5) / 2, 0.4, places=12)
        self.assertAlmostEqual(0.5 / 0.3, 1.666667, places=6)
        self.assertAlmostEqual(0.5 - 0.3, 0.2, places=12)
        # FLAG (no eta for the mass leg): mass_profile carries no
        # eta, so the "unifying" nonreciprocity parameter is stated
        # for only 2 of the 3 triad members.
        mass_line = [ln for ln in self.readme.splitlines()
                     if "mass_profile" in ln][0]
        self.assertNotIn("eta", mass_line)

    def test_temporal_assembly_implied_factors(self):
        # A_t = complexity x eta x efficiency with A_t = 2.1 and
        # eta = 0.5 forces complexity x efficiency = 4.2 exactly.
        self.assertAlmostEqual(2.1 / 0.5, 4.2, places=12)
        # If efficiency is a fraction (<= 1, unstated), complexity
        # must be >= 4.2; at efficiency 0.5 complexity would be 8.4.
        # Neither factor is given, so A_t = 2.1 is an input, not a
        # computed result -- nothing in the file derives it.
        self.assertAlmostEqual(4.2 / 0.5, 8.4, places=12)
        self.assertGreaterEqual(4.2 / 1.0, 4.2)
        # A_t > 1 also means A_t is not a 0-1 score like the
        # Assembly Index Scores used elsewhere in Cloud-9; the
        # section never says what scale A_t / A_c live on.
        self.assertGreater(2.1, 1.0)

    def test_mass_assembly_arithmetic(self):
        # Stated inputs only: 898, 5, 0.85 (no units stated).
        self.assertEqual(898 - 5, 893)
        self.assertAlmostEqual(898 / 5, 179.6, places=12)
        self.assertAlmostEqual((898 - 5) / 898, 0.994432, places=6)
        self.assertAlmostEqual(893 * 0.85, 759.05, places=9)
        # So 99.44% of the observed mass is "assembled" on these
        # numbers, and A_m = 759.05 / Lambda_QCD in whatever units
        # 898 / 5 are in.  Conditional values (Lambda_QCD assumed,
        # NOT stated in the README): 200 -> 3.79525, 250 -> 3.0362,
        # 300 -> 2.530167.  A_m = 0.85 only if Lambda_QCD = 893.
        for lam, expected in ((200, 3.79525), (250, 3.0362),
                              (300, 2.530167), (893, 0.85)):
            self.assertAlmostEqual(893 / lam * 0.85, expected,
                                   places=6)
        # FLAG (A_m not reproducible as printed): Lambda_QCD's value
        # and the mass units are absent, so no unique A_m follows
        # from the section; the spread above (2.53-3.80 for common
        # Lambda_QCD conventions) is the size of the ambiguity.
        self.assertNotIn("MeV", self.readme)
        self.assertNotIn("GeV", self.readme)

    def test_unified_A_c_not_computable(self):
        self.assertIn("# result['A_c_total'] = A_anyon + A_time + "
                      "A_mass + A_vacuum", self.readme)
        # FLAG (headline quantity underdetermined): of the four
        # addends, only A_time has a candidate stated value
        # (A_t = 2.1, inside time_profile -- and the snippet never
        # says A_time == A_t).  A_anyon (eta/sigma_t are not an
        # A), A_mass (needs Lambda_QCD), and A_vacuum (never
        # mentioned elsewhere, no input supplies it) are all
        # undefined, so A_c_total has no computable value.  Even
        # the most generous partial sum, 2.1 + 3.79525 (Lambda_QCD
        # assumed 200), is 5.89525 plus two unknowns.
        self.assertEqual(self.readme.count("A_vacuum"), 1)
        self.assertEqual(self.readme.count("A_anyon"), 1)
        self.assertAlmostEqual(2.1 + 893 / 200 * 0.85, 5.89525,
                               places=9)
        # The call also passes profiles as two lists of different
        # types (objects vs a dict) with no signature given.
        self.assertIn("compute_unified_A_c([anyon_profile, "
                      "time_profile], [mass_profile])", self.readme)

    # -- toy dynamics on the stated etas (labelled models) ----------------

    def test_nonreciprocal_coupling_eigenvalues(self):
        # Toy model (ours, not the README's -- it defines no eta):
        # coupling K = [[0, J(1+eta)], [J(1-eta), 0]], J = 1.
        # Eigenvalues are +/- sqrt(1 - eta^2): real for eta < 1,
        # coalescing at the exceptional point eta = 1, imaginary
        # (oscillatory) beyond.  At the stated etas:
        self.assertAlmostEqual(math.sqrt(1 - 0.3 ** 2), 0.953939,
                               places=6)
        self.assertAlmostEqual(math.sqrt(1 - 0.5 ** 2), 0.866025,
                               places=6)
        # Reciprocal limit eta = 0 recovers symmetric coupling,
        # eigenvalues +/-1; eta = 1 is the exceptional point.
        self.assertAlmostEqual(math.sqrt(1 - 0.0 ** 2), 1.0, places=12)
        self.assertAlmostEqual(math.sqrt(1 - 1.0 ** 2), 0.0, places=12)
        # Both stated etas sit in the real-spectrum regime, the
        # time-crystal eta = 0.5 halfway (in eta) to the EP.
        self.assertLess(0.3, 1.0)
        self.assertAlmostEqual(0.5 / 1.0, 0.5, places=12)
        # With uniform damping gamma = 0.1 (assumed), growth rates
        # -gamma +/- sqrt(1-eta^2): both toys have one growing mode.
        self.assertAlmostEqual(-0.1 + math.sqrt(1 - 0.3 ** 2),
                               0.853939, places=6)
        self.assertAlmostEqual(-0.1 + math.sqrt(1 - 0.5 ** 2),
                               0.766025, places=6)

    def test_newtons_third_law_imbalance_toy(self):
        # Toy reading of "Newton's Third Law" broken: force on 1 is
        # J(1+eta), on 2 is -J(1-eta), J = 1.  Net force (rate of
        # total momentum change) = 2*eta: 0 reciprocal, 0.6 at the
        # anyon eta, 1.0 at the time-crystal eta.
        for eta, net in ((0.0, 0.0), (0.3, 0.6), (0.5, 1.0)):
            self.assertAlmostEqual((1 + eta) - (1 - eta), net,
                                   places=12)
        # FLAG: the README gives no force, coupling J, or eta
        # definition for the acoustic system, so this quantifies
        # only the toy, not any NYU measurement.
        self.assertNotIn("J_tc =", self.readme)
        self.assertNotIn("J_anyon =", self.readme)

    def test_entropy_production_rotational_toy(self):
        # Toy: overdamped dx = (-x + omega * perp(x)) dt +
        # sqrt(2D) dW, D = 1, omega identified with eta (assumed;
        # README states no such identification).  Steady state is
        # isotropic with per-coordinate variance D, probability
        # current velocity omega*perp(x), and entropy-production
        # rate E|v|^2 / D = 2*omega^2 (k_B = 1 units).
        for omega, sigma in ((0.0, 0.0), (0.3, 0.18), (0.5, 0.5)):
            self.assertAlmostEqual(2 * omega ** 2, sigma, places=12)
        # Deterministic part spirals with period 2*pi/omega and
        # e-folding decay 1: at omega = 0.5 the amplitude after
        # one period is exp(-4*pi) = 3.49e-6, i.e. the rotation
        # is heavily damped, not a sustained time-crystal cycle,
        # in this toy.  Sustained oscillation would need the
        # eta > 1 / negative-damping regime, which neither stated
        # eta reaches.
        self.assertAlmostEqual(2 * math.pi / 0.5, 12.566371, places=6)
        self.assertAlmostEqual(math.exp(-2 * math.pi / 0.5),
                               3.487342e-06, delta=1e-11)
        self.assertAlmostEqual(math.exp(-2 * math.pi / 0.3),
                               8.019691e-10, delta=1e-14)

    def test_anyon_exchange_phase_and_sigma_t(self):
        # Standard anyon convention (not stated in the README):
        # exchange phase exp(i*pi*alpha), alpha = 0 boson,
        # alpha = 1 fermion, |phase| = 1 throughout.
        for alpha, phase in ((0.0, 1 + 0j), (0.5, 1j), (1.0, -1 + 0j)):
            z = cmath.exp(1j * math.pi * alpha)
            self.assertAlmostEqual(abs(z), 1.0, places=12)
            self.assertAlmostEqual(z.real, phase.real, places=12)
            self.assertAlmostEqual(z.imag, phase.imag, places=12)
        # sigma_t = d(alpha)/d(g_1D) = 0.15 read literally: a unit
        # change in g_1D moves alpha by 0.15 (e.g. 0.20 -> 0.35),
        # and traversing the full boson-fermion range alpha 0 -> 1
        # at that slope needs delta(g_1D) = 1/0.15 = 6.6667.
        self.assertAlmostEqual((0.35 - 0.20) / 1.0, 0.15, places=12)
        self.assertAlmostEqual(1 / 0.15, 6.666667, places=6)
        # FLAG: no alpha value, g_1D value/range, or units are
        # stated, so where on the boson-fermion axis the claimed
        # system sits cannot be told from the section.
        self.assertNotIn("alpha=", self.readme)
        self.assertNotIn("α=", self.repaired)

    # -- code block -------------------------------------------------------

    def test_code_imports(self):
        imports = [n for n in ast.walk(self.tree)
                   if isinstance(n, ast.ImportFrom)]
        self.assertEqual(len(imports), 1)
        self.assertEqual(imports[0].module,
                         "src.physics_bridges.nonreciprocity_module")
        names = [a.name for a in imports[0].names]
        self.assertEqual(names, ["compute_nonreciprocity",
                                 "anyon_exchange_factor",
                                 "acoustic_time_crystal_odes",
                                 "mass_assembly_index",
                                 "compute_unified_A_c"])
        # FLAG (mostly unused imports): only compute_unified_A_c is
        # ever called in the snippet; the other four imported
        # functions are never used, so the snippet exercises none
        # of the anyon / ODE / mass computations it advertises.
        called = {n.func.id for n in ast.walk(self.tree)
                  if isinstance(n, ast.Call)
                  and isinstance(n.func, ast.Name)}
        self.assertEqual(called,
                         {"NonreciprocityProfile",
                          "compute_unified_A_c"})
        self.assertEqual(set(names) - called,
                         {"compute_nonreciprocity",
                          "anyon_exchange_factor",
                          "acoustic_time_crystal_odes",
                          "mass_assembly_index"})

    def test_code_undefined_names(self):
        # FLAG (snippet cannot run as printed): NonreciprocityProfile
        # is constructed twice but never imported or defined, and
        # J_anyon / J_tc are used but never assigned.  Exactly three
        # undefined names, independent of whether the imported
        # module exists (unverified -- GitHub 429 in the fetch
        # round; see module docstring).
        loaded = {n.id for n in ast.walk(self.tree)
                  if isinstance(n, ast.Name)
                  and isinstance(n.ctx, ast.Load)}
        stored = {n.id for n in ast.walk(self.tree)
                  if isinstance(n, ast.Name)
                  and isinstance(n.ctx, ast.Store)}
        imported = {a.name for n in ast.walk(self.tree)
                    if isinstance(n, ast.ImportFrom)
                    for a in n.names}
        self.assertEqual(loaded - stored - imported,
                         {"NonreciprocityProfile", "J_anyon", "J_tc"})
        self.assertEqual(stored, {"anyon_profile", "time_profile",
                                  "mass_profile", "result"})
        # Keyword arguments actually passed, per profile:
        kwargs = {}
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                    and n.func.id == "NonreciprocityProfile":
                kwargs[tuple(sorted(k.arg for k in n.keywords))] = \
                    [k.value.value for k in n.keywords
                     if isinstance(k.value, ast.Constant)]
        self.assertEqual(kwargs[("J", "eta", "sigma_t")], [0.3, 0.15])
        self.assertEqual(kwargs[("A_t", "J", "eta")], [0.5, 2.1])

    # -- validation pipeline ----------------------------------------------

    def test_validation_pipeline_all_planned(self):
        section = self.readme.split("### Validation Pipeline "
                                    "Status")[1]
        rows = re.findall(r"\| \[(\d)\] ([^|]+) \| [^|]*Planned \|",
                          section)
        self.assertEqual([int(n) for n, _ in rows],
                         [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(section.count("Planned"), 7)
        # FLAG (status vs headline): 7/7 tests Planned, 0 done --
        # yet the opening line says the three discoveries already
        # "validate this thesis".  By the file's own pipeline, the
        # validation has not started.
        for done in ("Done", "Complete", "Passed", "PASS", "✅"):
            self.assertNotIn(done, section)
        self.assertIn("Analytical verification pending", section)
        # Pipeline coverage: anyon items [1][3], TNG analogy [2],
        # time-crystal ODE [4], eta-prime [5][6], biology [7].
        titles = [t.strip() for _, t in rows]
        self.assertIn("Reproduce anyon momentum tail", titles[0])
        self.assertIn("Time crystal ODE reproduction", titles[3])
        self.assertIn("mass shift verification", titles[4])
        self.assertIn("Biological circadian extension", titles[6])

    def test_unifying_principle_wording(self):
        self.assertIn("**complexity (A_c) requires causal closure, "
                      "and causal closure often requires broken "
                      "symmetries**", self.readme)
        # FLAG (undefined load-bearing terms): "causal closure" is
        # used twice, defined nowhere in the section; "often" is
        # the only quantifier on the thesis's second clause, and
        # no A_c value, threshold, or comparison case (reciprocal
        # system that fails to assemble) is given.
        self.assertEqual(self.readme.count("causal closure"), 2)
        self.assertNotIn("A_c =", self.readme)
        self.assertNotIn("A_c_total'] =", self.readme.replace(
            "A_c_total'] = A_anyon", "A_c_total'] : A_anyon"))

    # -- encoding ----------------------------------------------------------

    def test_double_encoded_text(self):
        # FLAG (mojibake in the live file): Greek letters, the
        # multiplication sign, minus, prime, em-dash, and the
        # yellow-circle emoji are double-encoded -- e.g. sigma
        # appears as U+00CF U+0083, eta as U+00CE U+00B7, the
        # emoji as U+00F0 U+009F U+009F U+00A1 -- and no correctly
        # encoded Greek letter appears anywhere.
        self.assertIn("Ï\x83_t", self.readme)          # sigma_t
        self.assertIn("Î·", self.readme)               # eta
        self.assertIn("Î_QCD", self.readme)           # Lambda_QCD
        self.assertIn("ð\x9f\x9f¡ Planned", self.readme)
        for greek in ("σ", "α", "η", "Λ", "×", "🟡"):
            self.assertNotIn(greek, self.readme)
        # The latin-1 -> utf-8 repair recovers the intended text,
        # confirming double encoding rather than missing glyphs.
        for greek in ("σ_t", "α", "η", "Λ_QCD", "🟡 Planned"):
            self.assertIn(greek, self.repaired)
        # Size check: fetched text re-encodes to 2719 utf-8 bytes,
        # matching the live file size in the docs/ listing; the
        # repaired text is 2651 bytes (68 bytes of mojibake bloat).
        self.assertEqual(len(self.readme.encode("utf-8")), 2719)
        self.assertEqual(len(self.repaired.encode("utf-8")), 2651)

    def test_section_is_fragment_not_standalone_readme(self):
        # The file opens mid-document (leading blank line, then a
        # level-2 heading) with no title, date, author, score, or
        # layer assignment -- unlike the C9-2026-*-README files.
        # Asserted as printed; there is no entry JSON beside it in
        # docs/ to cross-check (docs/ listing, 2026-12-16: the only
        # TRIAD file is this one, 2719 bytes).
        self.assertTrue(self.readme.startswith("\n## The 2026 Triad"))
        for token in ("Assembly Index Score", "Layer:", "Sandbox",
                      "Date:", "Author"):
            self.assertNotIn(token, self.readme)
        self.assertTrue(self.readme.rstrip().endswith("---"))


if __name__ == "__main__":
    unittest.main()
