"""Worked experiment for Cloud-9 note 18 (J0008+0128 companion).

What this computes
------------------
Kepler's third law applied to the note's stated figures: orbital
period 1217.19 days, companion mass 1.8-2.8 solar masses with
best fit 2.20, comparatively low eccentricity (no number stated).

1. The period is 3.332 years. In AU / solar-mass / year units,
   a^3 = M_total * P^2, so the semimajor axis is
   a = 2.231 * M_total^(1/3) AU. The note does NOT state the red
   giant's mass, so no single absolute separation can honestly be
   derived from the note alone -- that gap is the headline limit
   of this file, stated rather than papered over with an assumed
   primary mass.

2. What can be bounded: M_total exceeds the companion mass alone,
   so a exceeds 2.231 * M_companion^(1/3): more than about 2.71 AU
   at the 1.8-solar-mass end, 2.90 AU at the best fit, 3.14 AU at
   2.8 -- all strict lower bounds, with the true orbit wider by
   the factor ((M_primary + M_companion) / M_companion)^(1/3).

3. The relative orbital speed scales as 29.78 * sqrt(M_total / a)
   km/s; evaluated on the same lower-bound masses it is at least
   roughly 24-28 km/s across the companion range (again a bound,
   rising with the unknown primary mass). A circular-orbit
   simulation at the best-fit lower bound verifies the period
   comes back out at 1217 days when the orbit is integrated --
   Kepler consistency checked by motion, not just by formula.

4. The mass range itself: 2.8 / 1.8 = 1.56, a +-22% spread around
   the best fit -- wide enough to straddle the neutron-star /
   black-hole question, which is exactly where the note leaves it.

What this does NOT show
-----------------------
No radial-velocity amplitude is stated in the note, so the mass
function cannot be recomputed and the 1.8-2.8 range cannot be
re-derived here; it is taken as reported. No eccentricity number
is stated, so periastron/apastron cannot be computed. Nothing
here distinguishes a supermassive neutron star from a low-mass
black hole. Stdlib only, deterministic.
"""

import math
import unittest

PERIOD_DAYS = 1217.19
COMPANION_MASS_LOW, COMPANION_MASS_BEST, COMPANION_MASS_HIGH = 1.8, 2.20, 2.8
DAYS_PER_YEAR = 365.25
EARTH_ORBITAL_SPEED_KM_S = 29.78  # sqrt(G M_sun / 1 AU)


def period_years():
    return PERIOD_DAYS / DAYS_PER_YEAR


def semimajor_axis_au(total_mass_solar):
    """Kepler's third law: a^3 = M_total * P^2 (AU, Msun, yr)."""
    return (total_mass_solar * period_years() ** 2) ** (1.0 / 3.0)


def axis_coefficient():
    """a = coefficient * M_total^(1/3); coefficient from period alone."""
    return period_years() ** (2.0 / 3.0)


def relative_speed_km_s(total_mass_solar):
    a = semimajor_axis_au(total_mass_solar)
    return EARTH_ORBITAL_SPEED_KM_S * math.sqrt(total_mass_solar / a)


def simulated_period_days(total_mass_solar, steps=20000):
    """Integrate a circular two-body orbit; measure the period back.

    Units AU / Msun / yr with G = 4 pi^2. Leapfrog integration of
    the relative orbit, starting at (a, 0) with circular speed.
    This checks Kepler consistency by motion. Eccentricity is set
    to zero because the note states only "comparatively low".
    """
    a = semimajor_axis_au(total_mass_solar)
    mu = 4 * math.pi ** 2 * total_mass_solar
    x, y = a, 0.0
    vx, vy = 0.0, math.sqrt(mu / a)
    dt = period_years() / steps
    angle = 0.0
    previous = math.atan2(y, x)
    elapsed = 0.0
    for _ in range(steps * 2):
        r = math.hypot(x, y)
        ax, ay = -mu * x / r ** 3, -mu * y / r ** 3
        vx, vy = vx + ax * dt, vy + ay * dt
        x, y = x + vx * dt, y + vy * dt
        elapsed += dt
        current = math.atan2(y, x)
        delta = current - previous
        if delta < -math.pi:
            delta += 2 * math.pi
        angle += delta
        previous = current
        if angle >= 2 * math.pi:
            return elapsed * DAYS_PER_YEAR
    raise AssertionError("orbit did not close")


class J0008CompanionExperimentTests(unittest.TestCase):
    def test_period_in_years_and_axis_coefficient(self):
        self.assertAlmostEqual(period_years(), 3.332, delta=0.001)
        self.assertAlmostEqual(axis_coefficient(), 2.231, delta=0.001)

    def test_separation_lower_bounds_across_the_mass_range(self):
        # Strict lower bounds: total mass exceeds companion mass.
        self.assertAlmostEqual(semimajor_axis_au(COMPANION_MASS_LOW),
                               2.714, delta=0.005)
        self.assertAlmostEqual(semimajor_axis_au(COMPANION_MASS_BEST),
                               2.902, delta=0.005)
        self.assertAlmostEqual(semimajor_axis_au(COMPANION_MASS_HIGH),
                               3.145, delta=0.005)
        # Any primary mass widens the orbit beyond these bounds,
        # but only as the cube root: doubling total mass over the
        # best-fit companion alone widens a by just 26%.
        widened = semimajor_axis_au(2 * COMPANION_MASS_BEST)
        self.assertAlmostEqual(
            widened / semimajor_axis_au(COMPANION_MASS_BEST),
            2 ** (1.0 / 3.0), places=9)

    def test_relative_speed_lower_bounds(self):
        speeds = [relative_speed_km_s(m) for m in
                  (COMPANION_MASS_LOW, COMPANION_MASS_BEST,
                   COMPANION_MASS_HIGH)]
        self.assertAlmostEqual(speeds[0], 24.3, delta=0.2)
        self.assertAlmostEqual(speeds[1], 26.0, delta=0.2)
        self.assertAlmostEqual(speeds[2], 28.1, delta=0.2)
        self.assertTrue(speeds[0] < speeds[1] < speeds[2])

    def test_integrated_orbit_returns_the_stated_period(self):
        # At the best-fit lower-bound mass, integrating the orbit
        # gives back 1217.19 days (circular; see docstring).
        measured = simulated_period_days(COMPANION_MASS_BEST)
        self.assertAlmostEqual(measured, PERIOD_DAYS, delta=2.0)

    def test_mass_range_straddles_widely(self):
        self.assertAlmostEqual(
            COMPANION_MASS_HIGH / COMPANION_MASS_LOW, 1.556, delta=0.002)
        half_spread = (COMPANION_MASS_HIGH - COMPANION_MASS_LOW) / 2
        self.assertAlmostEqual(half_spread / COMPANION_MASS_BEST, 0.227,
                               delta=0.002)  # about +-23%


if __name__ == "__main__":
    unittest.main()
