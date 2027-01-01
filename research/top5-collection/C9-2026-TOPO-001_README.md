# C9-2026-TOPO-001
## Topological Data Analysis of Cosmic Web Structure via Persistent Homology

**Formal Cloud-9 research entry** | Research status: hypothesis / proposed validation

> **Audit status (2027-01-01):** Persistent homology is an established mathematical method with peer-reviewed applications to cosmological density fields and cosmic-web structure. The proposed relationship between persistence measurements and the Cloud-9 Cosmological Assembly Index (`A_c`) has not been demonstrated by the evidence recorded in this entry. Treat all Cloud-9-specific predictive claims below as hypotheses, not findings.

---

### Evidence status

| Statement | Status |
|---|---|
| Persistent homology can characterize multiscale topology in cosmological density fields and simulations. | Supported by published cosmology literature. |
| Persistent features can help describe clusters, filaments, walls, tunnels and void-related structure, depending on the field, filtration and interpretation. | Supported in defined research settings; the observable must be specified. |
| A particular halo's total `H1` persistence is a proxy for its `A_c`. | **Untested Cloud-9 hypothesis.** |
| High-`A_c` or pre-transition halos preferentially occupy high-persistence filament junctions. | **Untested Cloud-9 hypothesis.** |
| The expected Pearson correlation is greater than 0.75. | **Planning target only; not an observed result or evidence-based forecast.** |
| Persistence images improve quiescent/star-forming classification or an SNN's performance. | **Proposed experiment; no benchmark result supplied.** |
| The entry has been validated against Illustris/EAGLE and SDSS. | **Not substantiated here.** No dataset identifiers, scripts, outputs, citations or reproducible results were supplied. |

The original assembly score (0.89) and confidence score (0.92) are retained in the machine-readable record only as historical internal heuristic values. They are not calibrated probabilities, empirical confidence intervals, or measures of evidential support for the `A_c` hypothesis. The count of 669 automated research cycles describes a synthesis process; it does not constitute 669 independent experiments or peer-reviewed confirmations.

---

### What the method can and cannot establish

Persistent homology tracks the birth and death of topological features across a specified filtration. In three dimensions, Betti numbers conventionally describe connected components (`β0`), loops/tunnels (`β1`), and enclosed cavities (`β2`). Their physical interpretation depends on the construction of the field and filtration.

A `β1` feature is a one-dimensional homology class (a loop/tunnel), not automatically an individual cosmic filament or a direct measurement of filament length, mass, dynamical importance, or halo assembly history. Cosmic-web filament skeletons are also commonly extracted using density-field critical points and Morse–Smale complexes (for example, saddle-to-maximum manifolds). These related approaches should not be conflated.

Two distinct computational routes are possible:

1. **Gridded scalar density field:** construct a cubical complex and filter it by density or density contrast. State whether superlevel or sublevel sets are used and the sign/convention of the filtration.
2. **Discrete particle or galaxy sample:** construct an explicitly defined point-cloud filtration, such as a distance-to-measure, alpha-complex or Vietoris–Rips construction, with sampling and scale parameters stated. Do not describe these as interchangeable with a cubical density-field filtration.

For overdensity-focused analyses, a decreasing superlevel filtration of density contrast is a documented option. Underdensity-focused analyses may use a sublevel convention. The choice must match the scientific question and be fixed before comparing outcomes.

---

### Proposed Cloud-9 validation protocol

**Question:** Does a pre-specified topological descriptor add reproducible explanatory or predictive information about `A_c`, beyond established halo and environment covariates?

1. **Freeze the sample and definitions.** Record simulation release, snapshot/redshift, cosmology, particle/cell resolution, halo catalogue, halo selection, `A_c` version, units and inclusion criteria. Define the halo-centred region (including the proposed `2 R_vir` aperture) before inspecting correlations.
2. **Define the field.** Specify particle-to-grid assignment or tessellation estimator, density contrast `δ = ρ/ρ̄ − 1`, smoothing kernel and scale, grid resolution, treatment of masked/low-density cells, and boundary conditions. Periodic boundaries are appropriate only for a genuinely periodic simulation volume; do not impose them on isolated cutouts without justification.
3. **Choose one primary filtration and observable.** For example, pre-register a cubical-complex filtration on the density-contrast field and a precisely defined summary of the selected persistence diagram. Explain why the selected homology dimension represents the target phenomenon. Keep alternative filtrations and metrics as secondary/sensitivity analyses.
4. **Establish numerical stability.** Test resolution, smoothing, mass assignment, sample size, aperture and boundary choices. Report persistence diagrams/curves, Betti curves, units/normalization, code and software versions, and convergence behaviour.
5. **Use appropriate controls.** Compare against matched ΛCDM controls or suitable phase-randomized realizations that preserve the relevant power spectrum and selection properties. A simple white-noise comparison is not sufficient. Account for halo mass, concentration, environment, merger history and other plausible confounders.
6. **Test incremental value.** Use held-out halos or independent realizations. Report effect sizes, uncertainty intervals, calibration and out-of-sample performance, not only a Pearson coefficient. Correct for multiple testing if exploring many apertures, thresholds, homology dimensions or summary statistics.
7. **Only then consider machine learning.** Persistence-image/SNN classification must use leakage-safe splits, transparent baselines, class balance, ablations and held-out evaluation. Demonstrate improvement over simpler models before adding it to the production pipeline.

**Primary test:** estimate the association between the pre-registered topological descriptor and `A_c`, then test whether it adds out-of-sample explanatory/predictive value beyond the baseline covariates. The proposed `r > 0.75` is retained only as a historical target and must not guide tuning or be reported as an expected scientific result.

---

### Relationship to the Cloud-9 framework

The proposed connection between local cosmic-web topology and `A_c` is a potentially testable research question. It is not a demonstrated causal mechanism. A correlation, if found, would not by itself establish whether environment influences assembly, assembly influences environment, or both reflect shared underlying variables.

Cross-cluster links to quantum information, neuromorphic computing, causal sets, or biological networks are analogies or possible engineering directions unless a specific mathematical mapping and empirical test are supplied. They must not be presented as physical equivalences.

**No change to the Cloud-9 production estimator, baseline parameters, or reported scientific results is authorized by this research entry.**

---

### References

- Pranav, P. et al. (2017), “The topology of the cosmic web in terms of persistent Betti numbers,” *Monthly Notices of the Royal Astronomical Society*. DOI: 10.1093/mnras/stw2862. The paper develops density-field filtrations and persistent Betti-number methods for cosmic-web morphology.
- Wilding, G. et al. (2021), “Persistent homology of the cosmic web – I. Hierarchical topology in ΛCDM cosmologies,” *Monthly Notices of the Royal Astronomical Society* 507, 2968–2990. DOI: 10.1093/mnras/stab2326. Uses ΛCDM simulations to study the evolution of cosmic-web topology and persistence.
- Xu, X. et al. (2019), “Finding cosmic voids and filament loops using topological data analysis,” *Astronomy and Computing* 27, 34–52. DOI: 10.1016/j.ascom.2019.02.003. Presents a TDA method for voids and filament loops in simulated and observational datasets.

These references support the general use of TDA in cosmology. They do **not** validate the Cloud-9 `A_c` relationship proposed here.

---

### Audit trail

- Original formalization date: 2026-08-23.
- Original source description: synthesis of 669 automated research cycles (not independent experimental replications).
- Audit date: 2027-01-01.
- Audit outcome: retain as a research hypothesis; withdraw unsupported claims of completed simulation/observational validation and calibrated confidence.
- Next review: after a reproducible, documented TNG analysis has been completed and independently checked.
