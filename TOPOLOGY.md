# Cloud-9 topology: mathematical audit and research direction

**Status: the former Chern-marker proposal is deprecated and must not be used as a scientific measurement.**  
**Scope:** documentation correction only. No production estimator, cosmological parameter, or reported Assembly Index result is changed.

## Executive finding

The earlier `chern_marker_3d(rho)` proposal attempted to calculate a three-dimensional Chern marker directly from a normalized scalar density grid. That construction is not a Chern marker, does not calculate Berry curvature, and has no justified threshold. Do not run it, report its output as a topological invariant, or use it to flag Cloud-9 halos.

For a scalar cosmological density field, **persistent homology / topological data analysis (TDA)** is the better-supported route. It measures the topology of spatial excursion sets as a density threshold or smoothing scale changes. It does not measure quantum band topology and does not, by itself, establish an Assembly Index relationship.

## 1. Audit of the former proposal

The old proposal borrowed language from the CeRu\u2084Sn\u2086 Weyl–Kondo semimetal result and suggested applying it directly to a 128\u00b3 density grid. The analogy is not a valid mathematical transfer.

| Former claim or operation | Audit |
|---|---|
| A scalar density grid is sufficient to calculate a Chern marker | **Invalid.** A Chern invariant requires the relevant quantum/geometric structure: for example, Bloch states and Berry curvature, an appropriate interacting Green's-function formulation, or a real-space projector construction. A scalar mass-density array supplies none of these. |
| `grad(log rho) x grad(phi)` is Berry curvature | **Invalid.** This is a cross-gradient field built from two scalar fields; it is not derived from a Berry connection or quantum-state bundle. |
| The Fourier potential is a Poisson solution | **Not established as written.** The code does not specify a physical source convention, mean-density subtraction, units, boundary conditions, or a validated zero-mode treatment. |
| The parameter `B` defines an effective magnetic field | **Unused.** It does not enter the calculation. |
| The returned value lies in [-0.5, 0.5] | **Unsupported.** No mathematical bound of this form follows from the implemented expression. |
| `abs(C) > 0.1` is a topological threshold | **Unsupported.** No derivation, calibration, null distribution, or cited CeRu\u2084Sn\u2086 threshold supports it. |
| A value of this statistic plus z > 3 establishes non-stochastic assembly | **Invalid inference.** It combines an unvalidated statistic with a significance threshold without a calibrated joint null model. |

The source paper on CeRu\u2084Sn\u2086 reports an emergent Weyl–Kondo semimetal phase associated with quantum criticality and a spontaneous nonlinear Hall response. Its discussion of topology uses electronic spectral functions and a frequency-dependent Berry-curvature formulation around topological nodes. It does not propose computing a Chern marker from an astronomical density grid.

**Disposition:** the previous code and its `0.1` flag are withdrawn. They must not be copied into `complexity_analysis.py` or the Cloud-9 analysis pipeline.

## 2. What is defensible for a cosmological density field?

Persistent homology is an established mathematical method that has been applied to simulated cosmic-web density fields. It tracks how connected components, loops/tunnels, and enclosed cavities appear and disappear as the density filtration changes.

For a gridded density field, a defensible starting point is a **cubical complex**. For particle or point-catalogue data, suitable alternatives include Delaunay/alpha-complex or other point-cloud filtrations. A Vietoris–Rips construction should not be described as the default filtration for an already gridded scalar field.

Define a dimensionless density contrast, for example:

\[
\delta(\mathbf{x}) = \frac{\rho(\mathbf{x})}{\bar{\rho}} - 1.
\]

Then specify the excursion-set convention before calculating anything:

- **Superlevel sets** \(\{\mathbf{x}:\delta(\mathbf{x})\geq\nu\}\) follow overdense regions as threshold \(\nu\) changes.
- **Sublevel sets** \(\{\mathbf{x}:\delta(\mathbf{x})\leq\nu\}\) follow underdense regions and void-side structure.

The convention, filtration direction, field normalization, smoothing scale, and boundary treatment must be recorded. In three dimensions, the principal Betti numbers have the following interpretation:

| Statistic | Spatial feature |
|---|---|
| \(\beta_0\) | Connected components |
| \(\beta_1\) | Loops / tunnels |
| \(\beta_2\) | Enclosed cavities |

Persistence diagrams or Betti curves can summarize feature birth and death across the filtration. Persistence is a descriptor of the selected field and filtration; it is not automatically an Assembly Index or a causal measure.

## 3. Cloud-9 validation protocol

The existing repository entry [C9-2026-TOPO-001](research/top5-collection/C9-2026-TOPO-001_README.md) already proposes persistent homology for cosmic-web analysis. Its proposed relationship between total persistence and \(A_c\) remains a **hypothesis pending a reproducible experiment**. The entry's proposed correlation target is not an observed result.

A controlled experiment should proceed in this order:

1. **Freeze the observable.** Specify the density source, units, grid resolution, mass-assignment method, smoothing kernel and scale, filtration direction, homology dimensions, and boundary conditions.
2. **Choose the correct topology.** Use a cubical filtration for a regular density grid, or an explicitly justified point-cloud / tessellation method for particle data.
3. **Control boundaries.** Treat periodic simulation volumes as periodic domains where appropriate. Do not silently impose periodic boundaries on isolated halo cutouts; use a documented mask, relative-homology treatment, or boundary exclusion.
4. **Test numerical stability.** Repeat across grid resolutions, smoothing scales, mass-assignment choices, and reasonable density normalizations. Report which features persist across these choices.
5. **Build matched nulls.** Compare with appropriate phase-randomized or otherwise matched density fields and with ΛCDM control halos, preserving relevant power-spectrum, mass, redshift, selection, and survey properties as appropriate. White noise alone is not an adequate universal null.
6. **Test incremental value.** Compare TDA descriptors with \(A_c\), halo mass, concentration, environment, and merger-history controls. Use held-out halos and report uncertainty, effect sizes, and multiple-testing treatment.
7. **Separate association from explanation.** A correlation between persistence and \(A_c\) would not establish that one causes the other or that new physics is required.

No numerical threshold, expected correlation, or topology flag should be set before the observable and null model are specified and calibrated.

## 4. Relationship to the Assembly Index

Keep the measurements separate:

- **Assembly Index \(A_c\):** the project's estimator of temporal information/assembly, subject to its own provenance and validation requirements.
- **Persistent homology:** a multiscale descriptor of spatial topology in a specified density field.
- **Statistical significance:** a comparison against a defined null distribution, with finite-sample and model uncertainty reported.

TDA may become a complementary feature or predictor if the experiment demonstrates robust, out-of-sample information beyond existing halo properties. It must not be added to \(A_c\) by an arbitrary weighted sum or interpreted as an independent confirmation simply because both measures are large.

The proposed \(A_c=15\) baseline and all existing Cloud-9 numerical baselines remain unchanged by this document.

## 5. References

1. D. M. Kirschbaum et al., “Emergent topological semimetal from quantum criticality,” *Nature Physics* **22**, 218–224 (2026), DOI: [10.1038/s41567-025-03135-w](https://doi.org/10.1038/s41567-025-03135-w). This is the CeRu\u2084Sn\u2086 condensed-matter result; it is cited to define the boundary of the analogy, not as a cosmological method.
2. P. Pranav et al., “The topology of the cosmic web in terms of persistent Betti numbers,” *Monthly Notices of the Royal Astronomical Society* **465** (4), 4281–4310 (2017), DOI: [10.1093/mnras/stw2862](https://doi.org/10.1093/mnras/stw2862).
3. G. Wilding et al., “Persistent homology of the cosmic web – I. Hierarchical topology in \(\Lambda\)CDM cosmologies,” *Monthly Notices of the Royal Astronomical Society* **507** (2), 2968–2990 (2021), DOI: [10.1093/mnras/stab2326](https://doi.org/10.1093/mnras/stab2326).

## Change record

- The former `chern_marker_3d` proposal is retained here only as an audited, withdrawn proposal; it is not executable guidance.
- Persistent homology is identified as the preferred spatial-topology research direction because it is mathematically applicable to scalar density fields and has direct cosmological literature precedent.
- The Cloud-9 / \(A_c\) relationship remains untested until a reproducible, matched-control experiment is completed.
