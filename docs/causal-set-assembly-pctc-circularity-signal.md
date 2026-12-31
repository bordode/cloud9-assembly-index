# A loop the model forbids: causal sets, assembly, and postselected time travel

*Research note — 2026-12-30. Note 74. Prepared from a Kimi summary and critique shared by Dean on 2026-12-30, checked against primary sources below. Lane: L2/L3 — established theory papers beside a non-peer-reviewed preprint and an explicitly speculative Cloud-9 synthesis. Nothing here is evidence that time travel occurs in nature.*

## The question

Can assembly theory explain why closed timelike curves (CTCs) — paths that return to their own past — are not observed? The attractive slogan is that chronology protection might be statistical: CTCs require unusually assembled structure, so a probability weight such as \(P(C)\propto e^{-\beta A_c(C)}\) makes them exponentially rare.

That is a hypothesis to define and test, not a result. The Kimi summary shared by Dean overstated a toy exploration as proof. This note keeps the useful question and removes the circularity.

## What is established

**Postselected CTCs are a quantum-information model, not observed time travel.** Lloyd and colleagues formulated P-CTCs by combining teleportation with postselection and reported a photonic experiment simulating the model's grandfather-paradox behaviour. The authors were explicit that this could not test whether a general-relativistic CTC obeys the theory, or whether CTCs exist in our universe. A laboratory postselection is therefore not evidence that a photon, person, or signal travelled into the past.

**A causal set excludes CTCs by definition.** In Rideout and Sorkin's classical sequential growth dynamics, a causal set is a locally finite, partially ordered set. A partial order is acyclic. Consequently, a table entry saying “CTC? No” for every generated causal set contains no empirical information: the model assumed chronology from the start. A structure containing a genuine causal loop would no longer be a causal set in this sense, and its dynamics and meaning of time would need a new definition.

**Assembly index has a specific meaning.** In assembly theory it is the minimum number of recursive joining steps needed to construct an object from basic parts, normally considered with copy number. Counting gates in two differently drawn circuits can define a toy circuit-cost metric, but calling the result \(A_c=7\) versus \(5\) does not automatically make it the assembly index. The basic objects, joining rules, reuse rules, and minimization procedure must be stated before numbers can be reproduced or compared.

**A transient-CTC cosmic-string model exists as a preprint.** Jaime Mendoza Hernández's *CTCs from cosmic string formation* (arXiv:2612.10509v2, revised 2026-12-12) modifies a rotating Tipler-cylinder geometry with an exponential damping factor. In that prescribed geometry, the CTC-permitting region recedes as frame-dragging is suppressed, leaving a static cosmic-string remnant in the asymptotic limit. The weak energy condition is violated in the transient acausal region. This is an idealized, non-peer-reviewed mathematical model: the damping is inserted into the metric rather than derived from a realistic collapsing source, the cylinder retains extreme symmetry, and neither cosmic strings nor CTCs have been observed. It does not show that parts of the early universe merged through time warps.

Forward travel through ordinary relativistic time dilation is established. Backward travel, traversable wormholes, and early-universe CTCs remain theoretical possibilities without observational support. Hawking's chronology-protection conjecture also remains unproven.

## Where the earlier synthesis went circular

1. **Complexity suppression was built into the growth rule.** If code penalizes a complexity proxy and then reports a lower proxy, the result follows from the code. It does not show that Rideout–Sorkin dynamics suppress complexity. A custom penalized rule is a new model and must be named as one.
2. **The Boltzmann-like weight was assumed.** Nothing in a small simulation derives \(P(C)\propto e^{-\beta A_c(C)}\), determines \(\beta\), or explains why spacetime histories should be weighted that way.
3. **One run per method is not a distribution.** Without many seeds, uncertainty estimates, matched sizes, and predeclared metrics, values such as 16 versus 28 cannot support a general suppression claim.
4. **“Proved,” “quantum time travel is real,” and “chronology protection is statistical” do not follow.** The defensible wording is “explored in a toy model.”

## Worked toy check

`experiments/causal_assembly_circularity.py` runs transitive percolation over many seeds and measures two well-defined poset quantities: relation count and height. It also resamples relation counts with weights \(e^{-\beta \times \mathrm{relations}}\). The penalized mean is lower because the weighting was designed to prefer lower values. That is the circularity made visible, not a discovery about spacetime.

The same script records the elementary postselection bookkeeping for an ideal Bell projection: success probability \(1/4\), discarded fraction \(3/4\), before hardware noise and circuit-specific details. Any future free-tier IBM Quantum run should compare simulator and hardware postselected fidelity over many shots and report the discarded majority. No paid IBM use is proposed, and no hardware result is claimed here.

## The Cloud-9 reading (interpretive)

The surviving research question is narrower and better: can a precisely defined assembly-like cost be assigned to causal histories in a model that *permits* loops, and does an independently motivated dynamics then suppress those histories without inserting the answer? To answer it, Cloud-9 would need:

- a state space that explicitly includes cyclic histories, rather than a partial order that forbids them;
- a reproducible assembly-cost definition with basic parts, joining and reuse rules;
- a dynamics derived from stated principles, not a penalty chosen to produce suppression;
- many-seed comparisons against transitive percolation and Rideout–Sorkin growth using relation count, height, and other predeclared observables;
- a physical interpretation and value for \(\beta\), plus a prediction that could fail.

Until then, “time is what assembly looks like at scale” is a metaphor and research prompt, not a conclusion.

## Energy-retrieval addendum — identification uncertain

Dean also asked to add a recent article about a “new form of retreating/retrieving energy.” The exact article was not supplied, so identification uncertain. Two plausible recent candidates were checked rather than guessing silently:

- **Cambridge molecular-antenna LEDs:** Yu and colleagues reported in *Nature* in 2025 that organic molecules attached to insulating lanthanide-doped nanoparticles capture electrical energy and transfer triplet energy with over 98% efficiency, producing near-infrared LEDs at about 5 V. Coverage recirculated on 2026-12-29. This is a new route for delivering energy into an otherwise unpowerable material, not a new form of energy.
- **Graphene infrared harvesting:** HZDR researchers proposed in *Physical Review Applied* in 2026 that voltage-defined “electrical guardrails,” with a roughly 0.1 tesla magnetic field, could separate charge carriers generated when graphene absorbs light, potentially harvesting infrared photons silicon cells miss. This remains a theoretical proposal awaiting the planned experiment, not a demonstrated solar cell.

If Dean meant a different article, this addendum should be replaced with that source. Neither candidate supports CTCs or assembly-weighted chronology protection; at most, both illustrate how a new pathway can retrieve or redirect energy that an existing interface wastes.

## Sources

- Lloyd, S. et al. “Closed Timelike Curves via Postselection: Theory and Experimental Test of Consistency.” *Physical Review Letters* 106, 040403 (2011). DOI: 10.1103/PhysRevLett.106.040403.
- Rideout, D. P. & Sorkin, R. D. “Classical sequential growth dynamics for causal sets.” *Physical Review D* 61, 024002 (2000); arXiv:gr-qc/9904062.
- Kempes, C. P. et al. “Assembly theory and its relationship with computational complexity.” *npj Complexity* 2, 27 (2025). DOI: 10.1038/s44260-025-00049-9.
- Mendoza Hernández, J. “CTCs from cosmic string formation.” arXiv:2612.10509v2, revised 2026-12-12. Non-peer-reviewed preprint.
- Yu, Z. et al. “Triplets electrically turn on insulating lanthanide-doped nanoparticles.” *Nature* 647, 625–631 (2025). DOI: 10.1038/s41586-025-09601-y; University of Cambridge Cavendish Laboratory summary.
- Josiek, J., Queisser, F., Winnerl, S. & Schützhold, R. Magnetophotoelectric graphene proposal, *Physical Review Applied* (2026). DOI: 10.1103/k1y8-vr4y; HZDR press release, 2026-10-29.
- Kimi summary and critique shared by Dean, 2026-12-30. Discovery and framing route only; claims above follow the primary sources and the critique, not the summary's headline conclusions.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode, incorporating Kimi's critique as shared by Dean. Interpretive Cloud-9 reading is labelled as such; no assembly index for a CTC, causal set, or circuit is claimed to have been measured.
