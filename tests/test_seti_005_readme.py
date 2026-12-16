"""Worked experiment for docs/README_C9-2026-SETI-005.md.

What this computes
------------------
Checks every quantitative claim in the README ("First SETI Survey
Using ALMA", audit score 0.799) that can be checked without the real
ALMA archival data, against the README itself and against the ENTRY
dict embedded in research/c9_inject_seti_005.py (parsed from the
script's text with ast.literal_eval -- the repo script is read, never
imported or run; its main() writes to ~/c9_bus.jsonl etc.):

* audit-score arithmetic: the five sandbox scores T1-T5
  (0.95/0.90/0.88/0.45/0.35) and their mean/median vs. the stated
  overall 0.799 (FLAG: the plain mean is 0.706, and no weights are
  stated anywhere in the README or the script);
* bycatch arithmetic: 6,100,000 / 288,000 = 21.1806 (stated 21.18x),
  per-pointing counts over the stated 1,327 pointings, and what those
  per-pointing counts would imply inside one ALMA Band-3 primary beam
  (FLAG: ~18 million stars/deg^2 -- the 1,327-pointing bycatch cannot
  be ALMA pointings, so the README's "every telescope pointing"
  framing conflates two different surveys);
* frequency/wavelength arithmetic: 90.642 and 93.151 GHz inside
  Band 3 (84-116 GHz), wavelengths 3.31/3.22 mm, ratios to the
  1.42-1.66 GHz water hole, and the "~10^7x ISM scattering
  reduction" under the (unstated) nu^-4 scattering law, which does
  reproduce at order-of-magnitude level (0.89-1.85 x 10^7);
* ALMA geometry from the stated 50 x 12 m: geometric area
  5,654.9 m^2, equivalent single-dish diameter 84.85 m, primary-beam
  FWHM ~64/63 arcsec at the two frequencies;
* a worked radiometer / detection-threshold substrate (Gaussian
  false-alarm probabilities, SEFD and sigma scaling, and a seeded
  synthetic injection-recovery run) -- clearly labelled illustrative,
  because the README states no system temperature, efficiency,
  channel width, integration time, or detection threshold;
* the EIRP_min > 6.91e17 W claim inverted: implied flux at 1/10/100 pc
  and as a fraction of L_sun (FLAG: not reproducible from the README,
  which gives no distance for the "closest star" and no sensitivity
  parameters at all);
* null-result arithmetic: 0 detections among 28 target stars gives a
  95% upper limit of ~10.1% on the transmitting fraction under
  (unstated) uniform-sensitivity/independence assumptions;
* README <-> ENTRY consistency (frequencies, counts, multiplier,
  EIRP, clusters, cross-references, DOIs/arXiv ids), the script's
  bus/collection injection logic reimplemented in-test (collection
  dedupes by entry_id; the bus append does not -- FLAG), and
  chronology checks (FLAG: README "Compiled: 2026-07-23" predates its
  own tertiary press source dated 2026-07-24 and the ENTRY
  timestamp 2026-07-24).

What this does NOT show
-----------------------
Anything about the actual ALMA observations.  Verifying "no signals
were found", "no RFI", the 28 Gaia DR3 target stars, the Besancon
Galactic Model bycatch counts, or the EIRP limit would require the
real archival ALMA visibilities/spectra, the Gaia DR3 query, the BGM
simulation, and Mason et al.'s sensitivity parameters -- none of
which are in the repo or this sandbox, and none are fetched here
(no network).  The sandbox T1-T5 scores, cluster relevances, and
cross-reference strengths are curator judgements, not measured
quantities; only their internal arithmetic is testable.  The
radiometer numbers use explicitly assumed T_sys/efficiency/channel/
integration values to show scaling and the size of the missing-
parameter problem; they are not Mason et al.'s numbers and do not
confirm or refute 6.91e17 W.  Note also that, despite its name,
c9_inject_seti_005.py contains no signal injection-recovery or
detection code at all: it injects the entry metadata into a local
bus/collection file (FLAG below).
"""

import ast
import json
import math
import random
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first (test placed in repo tests/: ../docs, ../research),
# then the sandbox fetched copies (../sources/seti-005/{docs,research}).
README_CANDIDATES = [
    _HERE.parent / "docs" / "README_C9-2026-SETI-005.md",
    _HERE.parent / "sources" / "seti-005" / "docs"
    / "README_C9-2026-SETI-005.md",
]
SCRIPT_CANDIDATES = [
    _HERE.parent / "research" / "c9_inject_seti_005.py",
    _HERE.parent / "sources" / "seti-005" / "research"
    / "c9_inject_seti_005.py",
]

C_LIGHT = 299792458.0          # m/s, exact SI
K_BOLTZMANN = 1.380649e-23     # J/K, exact SI
PARSEC_M = 3.0856775814913673e16
L_SUN_W = 3.828e26             # IAU nominal solar luminosity, W
JY_SI = 1e-26                  # W m^-2 Hz^-1


def load_first(candidates):
    for path in candidates:
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "none of: " + ", ".join(str(p) for p in candidates))


def parse_entry(script_text):
    """Extract the ENTRY dict literal without executing the script."""
    tree = ast.parse(script_text)
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "ENTRY"
                        for t in node.targets)):
            return ast.literal_eval(node.value)
    raise AssertionError("ENTRY assignment not found in script")


def sandbox_scores(readme):
    return [float(m) for m in
            re.findall(r"\| T\d \|[^|]*\|[^|]*\| (0\.\d+) \|", readme)]


def gaussian_tail(sigma):
    """One-sided P(X > sigma) for standard normal X."""
    return 0.5 * math.erfc(sigma / math.sqrt(2.0))


class Seti005Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_first(README_CANDIDATES)
        cls.script = load_first(SCRIPT_CANDIDATES)
        cls.entry = parse_entry(cls.script)


class TestAuditScore(Seti005Base):
    def test_stated_score_everywhere(self):
        self.assertIn("Audit Score: 0.799", self.readme)
        self.assertIn("Overall: 0.799", self.readme)
        self.assertEqual(self.entry["audit_score"], 0.799)
        self.assertEqual(self.entry["sandbox_results"]["overall_score"],
                         0.799)
        self.assertEqual(self.entry["layer"], "LAYER 1")
        self.assertIn("Layer 1", self.readme)
        self.assertTrue(self.entry["sandbox_passed"])

    def test_component_scores_do_not_average_to_overall(self):
        scores = sandbox_scores(self.readme)
        self.assertEqual(scores, [0.95, 0.90, 0.88, 0.45, 0.35])
        mean = sum(scores) / len(scores)
        # FLAG (non-reproducing): plain mean is 0.706, median 0.88;
        # neither is the stated overall 0.799, and no weighting scheme
        # is given in the README or the script (the script stores only
        # the overall, not T1-T5).  Asserted as the true arithmetic;
        # the 0.799 is not silently "fixed" or reverse-engineered.
        self.assertAlmostEqual(mean, 0.706, places=12)
        self.assertAlmostEqual(sorted(scores)[2], 0.88, places=12)
        self.assertGreater(abs(mean - 0.799), 0.09)
        self.assertNotIn("weight", self.readme.lower())
        self.assertNotIn("sandbox_scores", self.script)
        # Even dropping the two weak heuristic tests does not give it:
        self.assertAlmostEqual(sum(scores[:3]) / 3, 0.91, places=12)
        # 0.799 also sits just below the round 0.80; no Layer-1
        # threshold is stated, so "PASSED" cannot be checked either.
        self.assertLess(0.799, 0.80)

    def test_cluster_and_crossref_arithmetic(self):
        clusters = {c["cluster"]: c["relevance"]
                    for c in self.entry["cluster_mapping"]}
        self.assertEqual(clusters,
                         {"C1": 0.35, "C3": 0.55, "C5": 0.40, "C6": 0.70})
        self.assertAlmostEqual(sum(clusters.values()) / 4, 0.50,
                               places=12)
        self.assertEqual(max(clusters, key=clusters.get), "C6")
        self.assertIn("**0.70**", self.readme)  # C6 bolded as max
        xrefs = {x["entry_id"]: x["strength"]
                 for x in self.entry["cross_references"]}
        self.assertEqual(xrefs, {"C9-2026-QG-005": 0.35,
                                 "C9-2026-COSMO-001": 0.45,
                                 "C9-2026-LEGACY-001": 0.30})
        # Cross-reference strengths echo T5 (QG-005, 0.35) and
        # T4 (COSMO-001, 0.45) exactly -- internally consistent.
        scores = sandbox_scores(self.readme)
        self.assertEqual(xrefs["C9-2026-QG-005"], scores[4])
        self.assertEqual(xrefs["C9-2026-COSMO-001"], scores[3])
        for value in list(clusters.values()) + list(xrefs.values()):
            self.assertIn("%.2f" % value, self.readme)


class TestBycatch(Seti005Base):
    def test_multiplier_reproduces(self):
        bgm, gaia = 6_100_000, 288_000
        self.assertIn("6,100,000", self.readme)
        self.assertIn("288,000", self.readme)
        self.assertIn("21.18", self.readme)
        self.assertAlmostEqual(bgm / gaia, 21.1805555556, places=9)
        self.assertEqual(round(bgm / gaia, 2), 21.18)
        tech = self.entry["technical_parameters"]
        self.assertEqual(tech["num_bycatch_stars_bgm"], bgm)
        self.assertEqual(tech["num_bycatch_stars_gaia"], gaia)
        self.assertEqual(tech["bycatch_multiplier"], 21.18)
        # "~21x" in the prose is a fair rounding of 21.18.
        self.assertEqual(round(bgm / gaia), 21)

    def test_per_pointing_counts_and_scope_flag(self):
        self.assertIn("1,327 pointings", self.readme)
        bgm_per = 6_100_000 / 1327
        gaia_per = 288_000 / 1327
        self.assertAlmostEqual(bgm_per, 4596.835, places=3)
        self.assertAlmostEqual(gaia_per, 217.031, places=3)
        # FLAG (scope conflation): the README intro says "every
        # telescope pointing captures ~21x more stars", and the
        # Technical Parameters block lists the bycatch totals next to
        # the ALMA parameters with no 1,327-pointing qualifier.  But
        # one ALMA Band-3 primary beam is only ~64 arcsec across
        # (~2.5e-4 deg^2, computed in TestFrequenciesAndArray), so
        # 4,597 BGM stars per ALMA pointing would mean ~1.8e7
        # stars/deg^2 -- i.e. ~7.6e11 stars over the whole sky.
        # The 1,327 pointings therefore cannot be ALMA pointings
        # (they belong to the secondary bycatch paper's wider-field
        # surveys); the multiplier does not describe an ALMA pointing.
        beam_deg2 = math.pi * (64.24 / 2 / 3600) ** 2
        self.assertAlmostEqual(beam_deg2, 2.5009e-4, places=7)
        density = bgm_per / beam_deg2
        self.assertGreater(density, 1.8e7)
        self.assertGreater(density * 41253, 7e11)  # whole-sky implied
        # The ALMA survey itself: 4 observations, 28 target stars.
        self.assertIn("4 archival", self.readme)
        self.assertEqual(self.entry["technical_parameters"]
                         ["num_archival_observations"], 4)
        self.assertEqual(self.entry["technical_parameters"]
                         ["num_target_stars"], 28)
        self.assertEqual(28 / 4, 7.0)  # mean targets per observation


class TestFrequenciesAndArray(Seti005Base):
    FREQS_GHZ = (90.642, 93.151)

    def test_band_and_wavelengths(self):
        self.assertIn("Band 3 (84", self.readme)
        self.assertIn("116 GHz", self.readme)
        for freq in self.FREQS_GHZ:
            self.assertGreaterEqual(freq, 84)
            self.assertLessEqual(freq, 116)
            self.assertIn(str(freq), self.readme)
        self.assertEqual(self.entry["technical_parameters"]
                         ["frequencies_ghz"], list(self.FREQS_GHZ))
        wavelengths_mm = [C_LIGHT / (f * 1e9) * 1e3
                          for f in self.FREQS_GHZ]
        self.assertAlmostEqual(wavelengths_mm[0], 3.307434, places=6)
        self.assertAlmostEqual(wavelengths_mm[1], 3.218349, places=6)
        self.assertAlmostEqual(self.FREQS_GHZ[1] - self.FREQS_GHZ[0],
                               2.509, places=12)
        self.assertEqual(116 - 84, 32)  # Band-3 width, GHz
        # Both frequencies are >35 GHz ("no prior surveys above
        # 35 GHz") by a factor ~2.6; the priority claim itself needs
        # the literature, not arithmetic, and is not verified here.
        self.assertAlmostEqual(self.FREQS_GHZ[0] / 35, 2.58977, places=5)
        self.assertIn("above 35 GHz", self.readme)

    def test_water_hole_ratios_and_scattering(self):
        self.assertIn("1.42", self.readme)
        self.assertIn("1.66 GHz", self.readme)
        ratios = [f / edge for f in self.FREQS_GHZ
                  for edge in (1.42, 1.66)]
        self.assertAlmostEqual(min(ratios), 54.6036, places=4)
        self.assertAlmostEqual(max(ratios), 65.5993, places=4)
        # "~10^7x reduction" in ISM scattering reproduces at
        # order-of-magnitude level ONLY under a nu^-4 law
        # (0.89e7 .. 1.85e7 across the band edges); the README never
        # states the exponent.  Under nu^-2 it would be only ~3-4e3.
        reductions = [r ** 4 for r in ratios]
        self.assertGreater(min(reductions), 0.8e7)
        self.assertLess(max(reductions), 2.0e7)
        self.assertLess(max(r ** 2 for r in ratios), 5000)
        # FLAG (wording): "ISM scattering is absent (~10^7x
        # reduction)" -- a 10^7 reduction is not absence.
        self.assertIn("scattering is absent", self.readme)
        # RFI "~2% vs ~40%": a 20x ratio / 38 percentage points, as
        # transcribed; no source or definition (fraction of what?)
        # is given, so it cannot be checked further.
        self.assertAlmostEqual(40 / 2, 20.0)
        self.assertIn("~2% vs. ~40%", self.readme)

    def test_array_geometry(self):
        self.assertIn("50", self.readme)
        self.assertIn("12m antennas", self.readme)
        area = 50 * math.pi * 6.0 ** 2
        self.assertAlmostEqual(area, 5654.866776, places=6)
        self.assertAlmostEqual(math.sqrt(50) * 12, 84.852814, places=6)
        # Primary-beam FWHM ~ 1.13 lambda/D (standard approx.; the
        # 1.13 factor is an assumption, not in the README).
        beams_arcsec = [1.13 * (C_LIGHT / (f * 1e9)) / 12.0 * 206265
                        for f in self.FREQS_GHZ]
        self.assertAlmostEqual(beams_arcsec[0], 64.241, places=3)
        self.assertAlmostEqual(beams_arcsec[1], 62.511, places=3)
        # FLAG (framing): a ~1 arcmin beam is the opposite of the
        # README's "every pointing is a wide-field survey" -- ALMA's
        # field of view is tiny; the bycatch argument comes from
        # other telescopes (see TestBycatch scope flag).
        self.assertLess(beams_arcsec[0], 70)
        self.assertIn("wide-field survey", self.readme)


class TestSensitivitySubstrate(Seti005Base):
    """Illustrative radiometer/threshold arithmetic.

    The README gives NO T_sys, aperture efficiency, channel width,
    integration time, or SNR threshold, so these assumed values
    (T_sys=60 K, eta=0.7, t=300 s) demonstrate scaling only.
    """

    def sefd_jy(self, t_sys=60.0, eta=0.7, n_ant=50, diameter=12.0):
        a_eff = eta * n_ant * math.pi * (diameter / 2) ** 2
        return 2 * K_BOLTZMANN * t_sys / a_eff / JY_SI

    def test_sefd_and_radiometer_scaling(self):
        sefd = self.sefd_jy()
        self.assertAlmostEqual(sefd, 41.8547, places=4)
        # Doubling antennas or halving T_sys halves SEFD.
        self.assertAlmostEqual(self.sefd_jy(n_ant=100), sefd / 2,
                               places=9)
        self.assertAlmostEqual(self.sefd_jy(t_sys=30.0), sefd / 2,
                               places=9)
        # sigma = SEFD / sqrt(n_pol * dnu * t): 5-sigma thresholds.
        for dnu, expected_5sigma in [(1.0, 8.5436), (1000.0, 0.27017),
                                     (1e6, 0.0085436)]:
            sigma = sefd / math.sqrt(2 * dnu * 300)
            self.assertAlmostEqual(5 * sigma, expected_5sigma, places=4)
        # sqrt scaling: 1000x the bandwidth -> sqrt(1000)x lower sigma.
        ratio = (sefd / math.sqrt(2 * 1 * 300)) / \
            (sefd / math.sqrt(2 * 1000 * 300))
        self.assertAlmostEqual(ratio, math.sqrt(1000), places=9)

    def test_false_alarm_thresholds(self):
        # One-sided Gaussian tails at common SETI thresholds.
        self.assertAlmostEqual(gaussian_tail(5), 2.8665e-7, places=11)
        self.assertAlmostEqual(gaussian_tail(6), 9.8659e-10, places=14)
        self.assertAlmostEqual(gaussian_tail(7), 1.2798e-12, places=16)
        # If a 32 GHz band were searched in 1 Hz channels
        # (3.2e10 trials -- an assumption, not a README number),
        # 5 sigma would yield ~9,173 expected false alarms and even
        # 6 sigma ~31.6; ~7 sigma is needed for <0.1 expected.
        # FLAG: the README states no threshold, channel width, or
        # trial count, so its "no signals / no RFI" cannot be
        # assessed for false-alarm control from the README alone.
        trials = 32e9
        self.assertAlmostEqual(gaussian_tail(5) * trials, 9172.85,
                               places=2)
        self.assertAlmostEqual(gaussian_tail(6) * trials, 31.571,
                               places=3)
        self.assertLess(gaussian_tail(7) * trials, 0.1)
        self.assertNotIn("sigma", self.readme.lower())
        self.assertNotIn("threshold", self.readme.lower())

    def test_seeded_injection_recovery_substrate(self):
        # Synthetic narrowband injection-recovery (NOT from the repo
        # script, which has no such code -- see FLAG in
        # TestInjectScript): unit-Gaussian noise, signal injected at
        # 6 sigma, detection threshold 5 sigma.  Analytic recovery
        # Phi(6-5) = 0.84134; seeded Monte Carlo must land near it,
        # and noise-only trials must produce ~no 5-sigma false alarms
        # in 40,000 draws (expected 0.011).
        self.assertAlmostEqual(1 - gaussian_tail(6 - 5), 0.841345,
                               places=6)
        rng = random.Random(20261216)
        n = 40_000
        recovered = sum(1 for _ in range(n) if rng.gauss(6.0, 1.0) > 5.0)
        self.assertAlmostEqual(recovered / n, 0.84015, places=5)
        self.assertLess(abs(recovered / n - 0.841345), 0.01)
        rng = random.Random(20261216)
        false_alarms = sum(1 for _ in range(n) if rng.gauss(0.0, 1.0) > 5.0)
        self.assertEqual(false_alarms, 0)
        self.assertLess(gaussian_tail(5) * n, 0.02)

    def test_eirp_not_reproducible_from_readme(self):
        self.assertIn("6.91", self.readme)
        self.assertEqual(self.entry["technical_parameters"]
                         ["eirp_min_watts"], 6.91e17)
        eirp = 6.91e17
        # Implied isotropic flux at the transmitter distance:
        # F = EIRP / (4 pi d^2).  No distance is stated, so tabulate.
        for dist_pc, expected in [(1, 5.7752e-17), (10, 5.7752e-19),
                                  (100, 5.7752e-21)]:
            flux = eirp / (4 * math.pi * (dist_pc * PARSEC_M) ** 2)
            self.assertAlmostEqual(flux / expected, 1.0, places=4)
        self.assertAlmostEqual(eirp / L_SUN_W, 1.8051e-9, places=13)
        # FLAG (non-reproducing): "Sensitivity calculation for
        # closest star" -- but the README gives no closest-star
        # distance, no SEFD/T_sys, no bandwidth, no integration
        # time, and no SNR threshold, so 6.91e17 W cannot be
        # recomputed or checked.  Under the illustrative assumptions
        # above (5 sigma, 300 s, 1 Hz channel) it would correspond
        # to a transmitter ~26,000 pc away; with a 1 kHz channel,
        # ~4,600 pc -- i.e. the implied distance swings by orders of
        # magnitude with the unstated parameters.
        self.assertNotIn("parsec", self.readme.lower())
        self.assertNotIn(" pc", self.readme)
        for dnu, expected_pc in [(1.0, 25999.0), (1000.0, 4623.0)]:
            s_min = 5 * self.sefd_jy() / math.sqrt(2 * dnu * 300) * JY_SI
            dist_pc = math.sqrt(eirp / (4 * math.pi * s_min * dnu)) \
                / PARSEC_M
            self.assertAlmostEqual(dist_pc / expected_pc, 1.0, places=3)
        # FLAG (direction): "EIRP_min > 6.91e17 W" reads as the
        # minimum detectable EIRP exceeding that value (a weaker
        # limit); the usual statement is that transmitters above
        # the limit would have been seen.  Ambiguous as written.
        self.assertIn("EIRP_min:       >", self.readme)

    def test_null_result_upper_limit(self):
        self.assertIn("No signals were found", self.readme)
        # 0/28: exact 95% upper limit on a per-star transmitting
        # fraction (independent, equal sensitivity -- assumptions
        # the README does not state) and the rule-of-three approx.
        self.assertAlmostEqual(1 - 0.05 ** (1 / 28), 0.101466, places=6)
        self.assertAlmostEqual(3 / 28, 0.107143, places=6)
        # Naively applying the 6.1M bycatch would give ~4.9e-7, but
        # that mixes the 1,327-pointing simulation with the ALMA
        # null and assumes uniform sensitivity to bycatch stars --
        # not a valid prevalence limit (see scope FLAG above).
        self.assertAlmostEqual(1 - 0.05 ** (1 / 6_100_000), 4.911e-7,
                               places=10)


class TestInjectScript(Seti005Base):
    def test_script_is_metadata_injection_not_signal_injection(self):
        # FLAG (naming/scope): despite "inject", the script contains
        # no signal injection-recovery, detection, or sensitivity
        # code -- it appends ENTRY to ~/c9_bus.jsonl, updates
        # ~/c9_collections.json, and writes ~/C9-2026-SETI-005_entry.json.
        lowered = self.script.lower()
        for absent in ("numpy", "gauss", "sigma", "sefd", "radiometer",
                       "threshold", "spectrum", "visibility"):
            self.assertNotIn(absent, lowered)
        self.assertIn('os.path.expanduser("~/c9_bus.jsonl")', self.script)
        self.assertIn('os.path.expanduser("~/c9_collections.json")',
                      self.script)
        # FLAG (README/script mismatch): the README's integration
        # command runs a different script with an argument --
        #   python3 ~/c9_inject_entry.py C9-2026-SETI-005_entry.json
        # -- while research/c9_inject_seti_005.py takes no arguments
        # and embeds ENTRY.  Following the README would not run this
        # script, and vice versa.
        self.assertIn("c9_inject_entry.py C9-2026-SETI-005_entry.json",
                      self.readme)
        self.assertNotIn("sys.argv", self.script)
        # The script imports sys but never uses it (dead import),
        # and main() writes to the home directory unconditionally
        # (no dry-run) -- one more reason it is read, not run, here.
        self.assertIn("import sys", self.script)
        self.assertEqual(self.script.count("sys."), 0)

    def test_injection_logic_reimplemented(self):
        # Reimplementation of the script's two update rules, in-test:
        # collection update dedupes by entry_id; bus append does not.
        # FLAG: re-running the script therefore duplicates the bus
        # event while the collection stays single -- asymmetric
        # idempotency, asserted here as the true logic.
        collections = {}
        bus = []

        def inject(entry):
            bus.append({"event_type": "entry_injected",
                        "entry_id": entry["entry_id"],
                        "payload": entry})
            coll = collections.setdefault(
                entry["collection"], {"entries": []})
            if entry["entry_id"] not in [e["entry_id"]
                                         for e in coll["entries"]]:
                coll["entries"].append(
                    {"entry_id": entry["entry_id"],
                     "audit_score": entry["audit_score"]})

        inject(self.entry)
        inject(self.entry)  # simulated re-run
        self.assertEqual(len(bus), 2)  # duplicated
        coll = collections[self.entry["collection"]]
        self.assertEqual(len(coll["entries"]), 1)  # deduped
        # ENTRY round-trips through JSON (the script json.dumps it).
        self.assertEqual(json.loads(json.dumps(self.entry)), self.entry)
        self.assertEqual(self.entry["collection"],
                         "C9-COLLECTION-2026-0723-WEEKLYSCIENCE")

    def test_readme_entry_consistency(self):
        tech = self.entry["technical_parameters"]
        self.assertEqual(tech["instrument"], "ALMA")
        self.assertEqual(tech["band"], "Band 3")
        # README spells it with the cedilla (mojibake in the fetched
        # copy); the script uses plain ASCII "Besancon".
        self.assertEqual(tech["galactic_model"],
                         "Besancon Galactic Model")
        self.assertIn("Galactic Model:", self.readme)
        primary = self.entry["source"]["primary"]
        self.assertEqual(primary["authors"][0], "Louisa A. Mason")
        self.assertIn("Louisa Mason (University of Manchester)",
                      self.readme)
        self.assertEqual((primary["journal"], primary["volume"],
                          primary["issue"], primary["pages"],
                          primary["year"]),
                         ("MNRAS", "536", "3", "2127-2134", 2025))
        self.assertEqual(2134 - 2127 + 1, 8)  # 8-page paper
        for identifier in ("10.1093/mnras/stae2714", "2411.19827",
                           "10.1093/mnras/staf2112", "2511.20231"):
            self.assertIn(identifier, self.readme)
            self.assertIn(identifier, self.script)
        self.assertEqual(self.entry["meta_pattern"],
                         "Structured Suppression of Dominant Mode")
        self.assertIn("Structured Suppression of Dominant Mode",
                      self.readme)
        self.assertEqual(self.entry["c9_notes"]["bus_priority"], 4)
        self.assertIn("Priority**: 4 (High)", self.readme)

    def test_chronology_flags(self):
        # FLAG (chronology): README "Compiled: 2026-07-23" predates
        # its tertiary RAS press source (2026-07-24) and the ENTRY
        # timestamps (2026-07-24T01:18:10Z); the popular article is
        # dated 2026-07-23, a day BEFORE the press release it
        # presumably covers.  Collection id embeds 0723 while the
        # script's week label is 2026-W30 (2026-07-24 is in W30 --
        # that part is consistent).
        self.assertIn("Compiled: 2026-07-23", self.readme)
        self.assertIn("2026, July 24", self.readme)
        self.assertIn("2026, July 23", self.readme)
        self.assertEqual(self.entry["timestamp_created"],
                         "2026-07-24T01:18:10Z")
        self.assertEqual(self.entry["source"]["tertiary"]["date"],
                         "2026-07-24")
        self.assertLess(date(2026, 7, 23), date(2026, 7, 24))
        self.assertEqual(date(2026, 7, 24).isocalendar()[1], 30)
        self.assertIn('"week": "2026-W30"', self.script)
        # "50-year fixation" on the water hole: from the 1971
        # water-hole proposal to 2026 is 55 years; from Project
        # Ozma (1960), 66.  "~50" is a rounding, not exact.
        self.assertIn("50-year fixation", self.readme)
        self.assertEqual(2026 - 1971, 55)


if __name__ == "__main__":
    unittest.main()
