"""Worked experiment for 01_flight_characteristics_analysis/Readme.md.

What this computes
------------------
The checkable arithmetic substrate behind the README's quantitative
claims, parsed from the fetched README itself (repo-layout path
01_flight_characteristics_analysis/Readme.md first, fallback to
../sources/flight-characteristics/Readme.md relative to this file):
Mach 3.3 converted to m/s, km/h and mph at sea-level and stratospheric
speeds of sound (a = sqrt(gamma*R*T)); what >10 g means in m/s^2, in
time/distance to reach Mach 3.3 from rest, and in turn radius at that
speed; the three dated power rows (1.59 / 0.85 / 1.19 GW) against
their power-to-weight figures, which jointly imply an unstated
~1,000 kg mass; the tons-of-TNT figures against the GW figures
(1 t TNT = 4.184 GJ), which jointly imply an unstated ~1 s duration;
the kinetic energy of the implied 1,000 kg mass at Mach 3.3 and the
speed each claimed energy would correspond to; the ~1.5 MJ/kg
energy-density claim and its "1,500x lithium-ion" ratio; the
"160x / 85x / 119x F-22" ratios and the baseline they imply; the
later "1,000x beyond human tech" line against those same ratios; and
the "~1-2 micrograms of antimatter per flight" claim against
E = 2*m*c^2 (antimatter plus an equal mass of matter).

What this does NOT show
-----------------------
Anything about whether the underlying UAP observations are real,
correctly measured, or correctly attributed.  This tests arithmetic
and internal consistency only; it does NOT validate the underlying
observations.  The README contains no velocities, altitudes,
accelerations, times, distances, masses, sample size, sensor data,
or per-case Mach/g values, and references no notebook, data file, or
source, so "100% exceed Mach 3.3", "all cases > 10 Gs", "all sensor
types detect the same anomalies", "no sensor bias", "Pacific Ocean
hotspot", and "linear relationships between velocity, acceleration,
and power" cannot be reproduced or refuted from anything in the
directory -- they are asserted below only as transcribed.  The
1,000 kg mass, ~1 s energy-release duration, and ~10,000 W/kg F-22
baseline are never stated in the README; they are reverse-engineered
from its own numbers.  Propulsion hypotheses (inertial mass
reduction, Alcubierre, quantum vacuum thrusters, exotic matter /
zero-point energy) carry no numbers and are not tested.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [
    # Repo layout: <repo>/tests/test_...py -> <repo>/01_.../Readme.md
    _HERE.parent / "01_flight_characteristics_analysis" / "Readme.md",
    # Sandbox fallback: fetched verbatim copy beside this batch.
    _HERE.parent / "sources" / "flight-characteristics" / "Readme.md",
]

G = 9.80665              # standard gravity, m/s^2
C = 299792458.0          # speed of light, m/s
TNT_J_PER_TON = 4.184e9  # conventional ton of TNT, joules
GAMMA = 1.4
R_AIR = 287.05           # specific gas constant of dry air, J/(kg*K)


def load_readme():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "Readme.md not found in: " + ", ".join(str(p) for p in _CANDIDATES))


def speed_of_sound(temp_k):
    return math.sqrt(GAMMA * R_AIR * temp_k)


def parse_power_table(readme):
    """Rows: | YYYY-MM-DD | GW | W/kg | **Nx F-22 Jet Engine** |"""
    rows = []
    for m in re.finditer(
            r"\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([\d.]+)\s*\|"
            r"\s*([\d,]+)\s*\|\s*\*\*(\d+)x F-22", readme):
        rows.append((date.fromisoformat(m.group(1)), float(m.group(2)),
                     int(m.group(3).replace(",", "")), int(m.group(4))))
    return rows


class TestTranscriptionAndMissingSubstrate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_readme()
        cls.rows = parse_power_table(cls.readme)

    def test_headline_claims_transcribed(self):
        for phrase in (
                "**100% of UAPs** exceed Mach 3.3 (faster than SR-71 Blackbird)",
                "**All cases** have acceleration > 10 Gs (human limit: ~10 Gs)",
                "0.38 tons of TNT equivalent** (1.59 GW power)",
                "0.20 tons of TNT equivalent** (0.85 GW power)",
                "~1.5 million J/kg (**1,500x lithium-ion batteries**)",
                "power-to-weight ratios 1,000× beyond human tech",
                "~1–2 micrograms of antimatter per flight"):
            self.assertIn(phrase, self.readme)

    def test_power_table_rows(self):
        self.assertEqual(
            self.rows,
            [(date(2004, 11, 14), 1.59, 1590614, 160),
             (date(2015, 1, 21), 0.85, 849426, 85),
             (date(2019, 7, 15), 1.19, 1191196, 119)])
        # The three dated cases span 2004-2019; intervals for the record.
        self.assertEqual((self.rows[1][0] - self.rows[0][0]).days, 3720)
        self.assertEqual((self.rows[2][0] - self.rows[1][0]).days, 1636)

    def test_no_data_notebook_or_per_case_values(self):
        # FLAG (unverifiable as filed): the directory holds only this
        # README.  It references no notebook (.ipynb), data file, URL,
        # sample size, velocity, altitude, time, distance, or mass,
        # and gives no per-case Mach or g value -- so "100%" and "all
        # cases" have no denominator or numerator anywhere to check.
        # If the three table rows were the whole sample, 100% would be
        # 3/3, but the README never says that.
        self.assertNotIn(".ipynb", self.readme)
        self.assertNotIn("http", self.readme)
        self.assertNotIn("kg)", self.readme.replace("J/kg)", "")
                              .replace("W/kg)", ""))
        self.assertIsNone(re.search(r"\bn\s*=\s*\d+", self.readme))
        self.assertIsNone(re.search(r"Mach\s*\d+\.\d+\s*\|", self.readme))
        for phrase in ("All sensor types detect the same anomalies",
                       "No sensor bias",
                       "Pacific Ocean is a hotspot",
                       "Linear relationships between velocity, "
                       "acceleration, and power"):
            self.assertIn(phrase, self.readme)
        # FLAG: those four claims likewise carry no counts, sensor
        # list, locations, or fitted coefficients to reproduce.


class TestMachAndGKinematics(unittest.TestCase):
    def test_speed_of_sound_vs_altitude(self):
        # ISA sea level 15 C and stratosphere -56.5 C.
        a_sea = speed_of_sound(288.15)
        a_strat = speed_of_sound(216.65)
        self.assertAlmostEqual(a_sea, 340.29, places=2)
        self.assertAlmostEqual(a_strat, 295.07, places=2)
        # Mach is altitude-dependent: the same Mach 3.3 is ~15% slower
        # in m/s in the stratosphere.  The README states no altitude,
        # so its Mach claim has no unique speed.
        self.assertAlmostEqual(a_sea / a_strat, 1.1533, places=4)

    def test_mach_3_3_in_si_and_imperial(self):
        v_sea = 3.3 * speed_of_sound(288.15)
        v_strat = 3.3 * speed_of_sound(216.65)
        self.assertAlmostEqual(v_sea, 1122.96, places=2)
        self.assertAlmostEqual(v_strat, 973.72, places=2)
        self.assertAlmostEqual(v_sea * 3.6, 4042.67, places=2)    # km/h
        self.assertAlmostEqual(v_strat * 3.6, 3505.41, places=2)  # km/h
        self.assertAlmostEqual(v_sea * 2.236936, 2512.00, places=2)   # mph
        self.assertAlmostEqual(v_strat * 2.236936, 2178.16, places=2)  # mph
        # FLAG (wording): "exceed Mach 3.3 (faster than SR-71)" treats
        # Mach 3.3 itself as the SR-71's speed, so an object at exactly
        # the threshold would merely match it; only the "exceed" makes
        # the parenthetical true, and no case speed is given to test.

    def test_ten_g_acceleration_arithmetic(self):
        a = 10 * G
        self.assertAlmostEqual(a, 98.0665, places=4)
        for v, t_expected, d_km in (
                (3.3 * speed_of_sound(288.15), 11.451, 6.430),
                (3.3 * speed_of_sound(216.65), 9.929, 4.834)):
            # From rest at a constant 10 g: t = v/a, d = v^2/(2a).
            self.assertAlmostEqual(v / a, t_expected, places=3)
            self.assertAlmostEqual(v * v / (2 * a) / 1000, d_km, places=3)
            # Consistency: mean speed v/2 over t covers the same d.
            self.assertAlmostEqual(0.5 * v * (v / a), v * v / (2 * a),
                                   places=6)
        # FLAG (simplification): "~10 Gs human limit" is stated with no
        # duration, direction, or onset rate, on which any human
        # tolerance figure depends; and with no stated delta-v or
        # delta-t for any case, ">10 Gs" itself cannot be recomputed
        # (a = delta-v/delta-t has neither input in the README).

    def test_turn_radius_at_mach_3_3_and_10_g(self):
        # Centripetal: a = v^2/r  ->  r = v^2/a, a = 10 g.
        for v, r_km in ((3.3 * speed_of_sound(288.15), 12.859),
                        (3.3 * speed_of_sound(216.65), 9.668)):
            self.assertAlmostEqual(v * v / (10 * G) / 1000, r_km, places=3)
        # Turn radius scales as v^2 and 1/g-load: doubling the g-load
        # halves r; at 20 g the stratospheric radius is ~4.83 km.
        v = 3.3 * speed_of_sound(216.65)
        self.assertAlmostEqual(v * v / (20 * G) / 1000, 4.834, places=3)
        self.assertAlmostEqual(
            (v * v / (10 * G)) / (v * v / (20 * G)), 2.0, places=12)


class TestPowerEnergyConsistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = parse_power_table(load_readme())

    def test_power_to_weight_implies_1000_kg(self):
        # mass = power / (power-to-weight).  The GW column is rounded
        # to 2 decimals, so the implied masses scatter around 1,000 kg.
        masses = [gw * 1e9 / pw for _, gw, pw, _ in self.rows]
        self.assertAlmostEqual(masses[0], 999.614, places=3)
        self.assertAlmostEqual(masses[1], 1000.676, places=3)
        self.assertAlmostEqual(masses[2], 998.996, places=3)
        for mass in masses:
            self.assertLess(abs(mass - 1000) / 1000, 0.002)
        # FLAG (unstated assumption): a 1,000 kg object mass is baked
        # into every power-to-weight figure but never stated or
        # sourced in the README.  Read the other way, the W/kg column
        # is the unrounded power for exactly 1,000 kg:
        unrounded_gw = [pw * 1000 / 1e9 for _, _, pw, _ in self.rows]
        self.assertEqual(unrounded_gw, [1.590614, 0.849426, 1.191196])
        self.assertEqual([round(gw, 2) for gw in unrounded_gw],
                         [1.59, 0.85, 1.19])

    def test_tnt_versus_gw_implies_one_second(self):
        # Tons of TNT is an energy; GW is a power.  They can only be
        # paired through a duration t = E/P, which the README omits.
        cases = [(0.38, 1.590614), (0.20, 0.849426)]  # unrounded GW
        durations = [tons * TNT_J_PER_TON / (gw * 1e9)
                     for tons, gw in cases]
        self.assertAlmostEqual(durations[0], 0.99956, places=5)
        self.assertAlmostEqual(durations[1], 0.98514, places=5)
        # Equivalently, 1 s at the stated power is the stated TNT
        # figure to its printed precision -- this part reproduces,
        # but only under the unstated ~1 s assumption (FLAG above).
        self.assertAlmostEqual(1.590614e9 / TNT_J_PER_TON, 0.380166,
                               places=6)
        self.assertAlmostEqual(0.849426e9 / TNT_J_PER_TON, 0.203018,
                               places=6)
        self.assertEqual(round(1.590614e9 / TNT_J_PER_TON, 2), 0.38)
        self.assertEqual(round(0.849426e9 / TNT_J_PER_TON, 2), 0.20)
        # The third row has no TNT figure; at 1 s it would be 0.28 t.
        self.assertAlmostEqual(1.191196e9 / TNT_J_PER_TON, 0.284703,
                               places=6)

    def test_kinetic_energy_at_mach_3_3_vs_claimed_energy(self):
        # KE of the implied 1,000 kg at Mach 3.3, both altitudes.
        for v, ke_gj, tons in (
                (3.3 * speed_of_sound(288.15), 0.630525, 0.150699),
                (3.3 * speed_of_sound(216.65), 0.474070, 0.113305)):
            ke = 0.5 * 1000 * v * v
            self.assertAlmostEqual(ke / 1e9, ke_gj, places=6)
            self.assertAlmostEqual(ke / TNT_J_PER_TON, tons, places=6)
        # FLAG (gap, not contradiction): even the smallest claimed
        # energy (0.849 GJ) exceeds the Mach-3.3 kinetic energy of the
        # implied mass by 1.35x (sea level) to 1.79x (stratosphere),
        # and the largest (1.591 GJ) by 2.52x to 3.36x.  The README
        # gives no velocity, efficiency, or loss model bridging this,
        # so the energy figures do not follow from Mach 3.3 + 1,000 kg.
        self.assertAlmostEqual(0.849426 / 0.630525, 1.347, places=3)
        self.assertAlmostEqual(1.590614 / 0.474070, 3.355, places=3)

    def test_speed_each_claimed_energy_would_imply(self):
        # v = sqrt(2E/m) for m = 1,000 kg, E = the 1 s energies.
        speeds = [math.sqrt(2 * pw * 1000 / 1000)
                  for _, _, pw, _ in self.rows]
        self.assertAlmostEqual(speeds[0], 1783.60, places=2)
        self.assertAlmostEqual(speeds[1], 1303.40, places=2)
        self.assertAlmostEqual(speeds[2], 1543.50, places=2)
        # In Mach terms (stratospheric sound speed): 6.04 / 4.42 / 5.23
        # -- all above the Mach 3.3 headline, consistent in direction
        # with "exceed Mach 3.3" but nowhere stated or derived.
        machs = [v / speed_of_sound(216.65) for v in speeds]
        self.assertAlmostEqual(machs[0], 6.045, places=3)
        self.assertAlmostEqual(machs[1], 4.417, places=3)
        self.assertAlmostEqual(machs[2], 5.231, places=3)

    def test_energy_density_figure(self):
        # E/m for the implied 1,000 kg: 1.591 / 0.849 / 1.191 MJ/kg.
        densities = [pw for _, _, pw, _ in self.rows]  # W/kg over 1 s
        self.assertEqual(densities, [1590614, 849426, 1191196])
        # "~1.5 million J/kg" matches only the largest case, rounded
        # down by 5.7%; the other two cases are 43% and 21% below it.
        self.assertAlmostEqual(1.5e6 / 1590614, 0.943, places=3)
        self.assertAlmostEqual(849426 / 1.5e6, 0.566, places=3)
        self.assertAlmostEqual(1191196 / 1.5e6, 0.794, places=3)
        # It also silently inherits the unstated 1 s duration: W/kg
        # becomes J/kg only after multiplying by that second.

    def test_lithium_ion_ratio_does_not_reproduce(self):
        # FLAG (non-reproducing): "1.5 million J/kg (1,500x lithium-ion)"
        # implies a lithium-ion specific energy of 1,000 J/kg
        # = 0.278 Wh/kg.  Real cells are roughly 150-300 Wh/kg
        # (540,000-1,080,000 J/kg); at a representative 250 Wh/kg
        # = 900,000 J/kg the true ratio is ~1.7x, not 1,500x -- the
        # claim is off by a factor of ~900, consistent with confusing
        # Wh/kg with J/kg.  Asserted as the true arithmetic.
        implied = 1.5e6 / 1500
        self.assertEqual(implied, 1000.0)
        self.assertAlmostEqual(implied / 3600, 0.2778, places=4)  # Wh/kg
        self.assertAlmostEqual(1.5e6 / (250 * 3600), 1.667, places=3)
        for wh_per_kg in (150, 300):
            ratio = 1.5e6 / (wh_per_kg * 3600)
            self.assertGreater(ratio, 1.3)
            self.assertLess(ratio, 2.8)

    def test_f22_ratios_imply_unstated_baseline(self):
        # Each ratio implies an F-22 baseline power-to-weight:
        baselines = [pw / ratio for _, _, pw, ratio in self.rows]
        self.assertAlmostEqual(baselines[0], 9941.34, places=2)
        self.assertAlmostEqual(baselines[1], 9993.25, places=2)
        self.assertAlmostEqual(baselines[2], 10010.05, places=2)
        # i.e. a round ~10,000 W/kg baseline (10 MW at 1,000 kg),
        # never stated or sourced.  Against exactly 10,000 W/kg the
        # ratios are 159.06 / 84.94 / 119.12:
        exact = [pw / 10000 for _, _, pw, _ in self.rows]
        self.assertAlmostEqual(exact[0], 159.0614, places=4)
        self.assertAlmostEqual(exact[1], 84.9426, places=4)
        self.assertAlmostEqual(exact[2], 119.1196, places=4)
        # FLAG (rounding): printed 160x is not the nearest integer to
        # 159.06 (that is 159); 85x and 119x are.  160x only works as
        # two-significant-figure rounding, applied to one row only.
        self.assertEqual([round(x) for x in exact], [159, 85, 119])
        self.assertEqual([r[3] for r in self.rows], [160, 85, 119])

    def test_thousand_x_line_contradicts_table(self):
        # FLAG (internal inconsistency): the later summary claims
        # power-to-weight "1,000x beyond human tech", but the README's
        # own table puts the same quantities at 85x-160x its F-22
        # baseline -- a factor of 6.25x to 11.76x lower.  Both cannot
        # describe the same comparison; no second baseline is given.
        for ratio in (160, 85, 119):
            self.assertGreater(1000 / ratio, 6.0)
        self.assertAlmostEqual(1000 / 160, 6.25, places=2)
        self.assertAlmostEqual(1000 / 85, 11.765, places=3)
        # Against the implied 10,000 W/kg baseline, 1,000x would be
        # 10,000,000 W/kg = 10 GW for 1,000 kg -- no row is near it.
        self.assertEqual(1000 * 10000 * 1000 / 1e9, 10.0)


class TestAntimatterClaim(unittest.TestCase):
    def test_one_to_two_micrograms_energy(self):
        # Annihilation of m kg antimatter with m kg matter: E=2mc^2,
        # at 100% conversion (the most favourable assumption).
        for ug, gj, tons in ((1, 0.179751, 0.042962),
                             (2, 0.359502, 0.085923)):
            energy = 2 * ug * 1e-9 * C * C
            self.assertAlmostEqual(energy / 1e9, gj, places=6)
            self.assertAlmostEqual(energy / TNT_J_PER_TON, tons, places=6)

    def test_antimatter_needed_for_claimed_energies(self):
        # FLAG (non-reproducing): supplying the README's own claimed
        # energies needs 4.73-8.85 micrograms of antimatter (plus an
        # equal mass of matter), not "~1-2 micrograms per flight" --
        # short by a factor of ~2.4x even for the smallest case at
        # 2 ug, and ~8.8x for the largest at 1 ug.  Any conversion
        # efficiency below 100% widens the gap.
        needed_ug = [pw * 1000 / (2 * C * C) * 1e9
                     for pw in (1590614, 849426, 1191196)]
        self.assertAlmostEqual(needed_ug[0], 8.849, places=3)
        self.assertAlmostEqual(needed_ug[1], 4.726, places=3)
        self.assertAlmostEqual(needed_ug[2], 6.627, places=3)
        for need in needed_ug:
            self.assertGreater(need, 2.0)
        self.assertAlmostEqual(needed_ug[1] / 2, 2.363, places=3)
        self.assertAlmostEqual(needed_ug[0] / 1, 8.849, places=3)


if __name__ == "__main__":
    unittest.main()
