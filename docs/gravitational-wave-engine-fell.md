# A rocket made of spacetime ripples: Fell's gravitational engine and the technosignature it would leave

*Research note — 2026-12-18. Lane: L2 — arXiv preprint (not peer-reviewed) with independent coverage, Dec 2026. Basis: ScienceAlert and Phys.org coverage read 2026-12-18 (see Sources); the arXiv paper itself was not read firsthand for this note.*

## The finding

Shaun David Brocus Fell of the Advanced Propulsion Laboratory at Applied Physics (New York) posted a preprint, "The Gravitational Engine: Generating Steady Thrust from Asymmetric Gravitational Wave Emission" (arXiv:2612.13617), asking whether the "superkick" that punts a newly merged black hole across space — asymmetric gravitational-wave emission carrying away linear momentum — could be frozen into a steady engine. Design one: two identical spheres of extremely dense (nuclear/neutron-star) matter orbiting each other, spinning in opposite directions with axes held in the superkick orientation, connected so they cannot spiral in, with an external power source replenishing lost energy and angular momentum. The worked example is staggering: for 1 g of acceleration, two neutron stars of 1.4 solar masses in 22 km spheres, spinning ~100 times a second and orbiting ~43 times a second. No material is proposed that could withstand the connecting rod's stresses.

Design two borrows the end-fire antenna array from radio astronomy: multiple pairs of non-spinning orbiting spheres stacked along a common axis, spaced and phase-lagged so their gravitational waves interfere constructively in one direction and destructively in the other — "the upwards emission is the music and the downwards direction is the noise." A stack of 16 pairs reportedly reaches 92.3% of the thrust-per-power limit of an ideal photon rocket, without anything exceeding light speed. Fell also reportedly shows no finite source can radiate into exactly one hemisphere — the photon-rocket limit can be approached, never matched (quadrupole alone tops out at 66.7%, the next level at 82.7%).

The point is not building one. Applied Physics searches for evidence of technological civilizations; such an engine would leave a distinctive gravitational-wave signature, and next-generation detectors expected in roughly the next decade could in principle pick up a strong enough signal. The paper gives searchers a concrete waveform to look for.

## Worked experiment

`experiments/gravitational_engine_limits.py` (7 tests, all passing) does toy thrust/power arithmetic only — no general-relativity simulation. An ideal photon rocket gives F = P/c: about 3.34 N per gigawatt radiated. At the reported 92.3% efficiency that is about 3.08 N/GW — impressive as a fraction of a fundamental limit, tiny as engineering thrust. Sustaining 1 g on a modest 1,000 kg craft (9,810 N) at 92.3% would require radiating about 3.2 × 10^12 W as gravitational waves. The experiment verifies the efficiency stays below the photon limit, the power/thrust inverse, and asymmetry bookkeeping; it measures nothing about whether Fell's GR calculation is correct.

## The Cloud-9 reading (interpretive)

For Cloud-9, the interest is the assembly signature. A gravitational engine is an object whose existence would be announced by the structured, phased emission of its parts — sixteen pairs whose timing must be assembled and maintained against dissipation, or the thrust cancels. That is a technosignature in the strict sense: a pattern that undirected processes do not produce, detectable in principle before the object is seen. The limits stay plain: preprint, not peer-reviewed; neutron-star-scale materials; no proposed rod material; power requirements astronomical; coverage read, paper not read firsthand; no assembly index measured. The Cloud-9 reading is interpretive.

## Sources

- ScienceAlert, "A Physicist Has Designed a Theoretical Engine That Runs on Gravitational Waves," Dec 2026. https://www.sciencealert.com/a-physicist-has-designed-a-theoretical-engine-that-runs-on-gravitational-waves — superkick inspiration, two-sphere and stacked-pair designs, 92.3% of photon-rocket thrust at same power.
- Phys.org, "Could a spacecraft surf its own gravitational waves?" 2026-12-14. https://phys.org/news/2026-12-spacecraft-surf-gravitational.html — 1.4-solar-mass / 22 km example, 16-pair 92.3%, technosignature purpose, arXiv DOI 10.48550/arxiv.2612.13617.
- Dean's ScienceAlert share, 2026-12-18 — discovery route.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Findings attributed to the sources above.
