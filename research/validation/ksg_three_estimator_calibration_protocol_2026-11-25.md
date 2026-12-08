# Three-estimator KSG calibration protocol

**Status:** draft protocol; implementation manifest and preregistration pending  
**Date opened:** 2026-11-25  
**Scope:** synthetic statistical calibration of the recovered historical v3 KSG-style estimator against complete KSG Type I and Type II implementations  
**Non-goal:** changing the historical v3 estimator, archived ensemble, or archived (A_c) values

## 1. Research question

How do the recovered historical estimator, complete KSG Type I, and complete KSG Type II behave under controlled distributions with known mutual information, especially as sample size, neighbourhood parameter, ties, and quantization change?

The study separates:

1. implementation agreement (whether independent implementations compute the same defined algorithm);
2. statistical calibration (bias, variance, and error relative to known mutual information);
3. robustness under ties/quantization (where continuous-data estimator assumptions may no longer apply);
4. consequences of the historical non-negative clipping operation.

A passing implementation cross-check is not statistical validation. A good Gaussian result is not validation on spatially structured cosmological fields.

## 2. Methods under comparison

All three methods receive exactly the same paired ((X,Y)) observations for each replicate. The complete KSG Type-I and Type-II equations (8) and (9) use natural logarithms and return nats; convert their raw values to bits by dividing by ln(2) for comparison with population MI in bits. The recovered historical function, by contrast, converts its internally computed nat value to bits after applying non-negative clipping, and its public return value is already clipped bits. Do not divide that returned value by ln(2) again. For H, expose the pre-clipping, pre-conversion nat value through a separate diagnostic reproduction, verify that its clipped bit output matches the untouched historical function, and report raw nats, clipped nats, and returned bits distinctly.

### H — historical v3 implementation

Use the recovered historical function unchanged. The audited source is `research/null-ensemble/cloud9_null_ensemble_v3.py`, function `ksg_mi_2d`; its current Git blob SHA on `audit/null-ensemble-v3-provenance` is `32e4b0c97659367470e82512c1571d2a67b478d2`. It builds a joint cKDTree with the L-infinity norm, requests `k+1` neighbours, and takes `dists[:, k]` as the kth radius. It then adds `1e-12` to that radius and performs inclusive `query_ball_point` marginal counts at the same joint radius in X and Y, subtracting one to exclude the anchor. The digamma expression adds one back through `ψ(n_x+1)` and `ψ(n_y+1)`, and uses `ψ(k) - mean[ψ(n_x+1)+ψ(n_y+1)] + ψ(N)`: a historical hybrid with Type-I-style digamma terms and inclusive, epsilon-expanded marginal counts, not complete Type I or Type II. It has no Type-II `-1/k` correction and does not use separate Type-II projected radii. It clips `max(0, mi)` and then divides by `ln(2)`, so the function returns non-negative bits. For `N < k+2`, it returns `0.0` bits. Preserve the source and record its commit and SHA-256. Do not repair, reinterpret, or silently normalize its behaviour inside this arm. cKDTree's exact kth-neighbour tie selection must be characterized by fixtures rather than assumed to be uniquely defined.

For diagnosis, a separate function may reproduce the exact historical calculation while returning the unmodified nat value before clipping/conversion, the clipped nat value, and the final bit value. It must not alter neighbour selection or counts. Verify that its final bit value matches the untouched original function on a frozen test set, including the `N < k+2` early-return case.

### I — complete KSG Type I

Implement the complete Type-I algorithm from Kraskov, Stögbauer & Grassberger (2004), not a hybrid. Use the joint-space maximum-norm kth-neighbour radius ε(i)/2. For each anchor i, count other observations (exclude the anchor itself) with |x_j−x_i| < ε(i)/2 and |y_j−y_i| < ε(i)/2. Denote these counts n_x(i), n_y(i). The paper equation (8) is: I^(1) = ψ(k) + ψ(N) − mean_i[ψ(n_x(i)+1) + ψ(n_y(i)+1)]. The strict marginal boundary is part of this estimator. Exact kth-distance ties have probability zero under the continuous model assumed in the derivation; do not silently resolve them by random jitter. Record raw MI before any optional clipping.

### II — complete KSG Type II

Implement the complete Type-II algorithm from Kraskov et al. (2004). For each anchor, determine ε_x(i)/2 and ε_y(i)/2 as the maximum absolute X and Y projections, respectively, among the k selected joint-space neighbours. These radii can be set by different neighbours. Count observations including the anchor itself satisfying |x_j−x_i| ≤ ε_x(i)/2 and |y_j−y_i| ≤ ε_y(i)/2, respectively. Denote these counts n_x(i), n_y(i). This inclusion is required by the ψ(n_x) and ψ(n_y) terms in Eq. (9); the anchor has zero marginal distance and is therefore counted. The paper equation (9) is: I^(2) = ψ(k) − 1/k + ψ(N) − mean_i[ψ(n_x(i)) + ψ(n_y(i))]. The marginal boundary is inclusive for Type II. The paper notes that additional exact boundary coincidences have zero probability under its continuous-data assumptions; constructed ties must therefore be treated as a separately specified stress/fixture policy, not as ordinary continuous observations. Do not substitute the joint radius for both marginal radii or use only the single kth-neighbour point projections. The production implementation and independent reference must use the same declared anchor-inclusion/exclusion, boundary and tie conventions.

Primary reference: Kraskov, Stögbauer & Grassberger (2004), “Estimating mutual information,” Physical Review E 69, 066138, DOI: 10.1103/PhysRevE.69.066138. Also record the published erratum, Physical Review E 83, 019903 (2011). The paper defines both estimators using natural logarithms, so their native output is in nats.

## 3. Relationship to earlier known-MI calibration work

A related calibration harness exists on the separate evidence-boundary review branch, `review/cloud9-evidence-boundary-audit-2026-11-09`, at `scripts/run_mi_estimator_calibration.py`. Its function `ksg_mi_2d_raw` is explicitly unclipped, but its estimator geometry and equation use the same historical convention described for H: joint L-infinity kth-neighbour radius, addition of `1e-12`, inclusive marginal ball queries, anchor subtraction followed by ψ(n_x+1) and ψ(n_y+1), and conversion from nats to bits. It is therefore **not a complete strict-boundary KSG Type-I implementation** as specified in this protocol. It is an unclipped diagnostic implementation of the historical H convention.

Consequently, results produced by that harness must be attributed to the historical-radius/inclusive-count convention unless a separate source-level audit establishes otherwise. They must not be relabelled as Type-I calibration results merely because the file or result metadata uses the label “KSG-1”. The harness is useful prior known-MI evidence for H's unclipped form, but it does not replace the paired H/I/II comparison defined here. Do not duplicate its Gaussian calibration grid; reuse its established generation and summary design where compatible, while implementing and independently checking the missing complete Type-I and Type-II arms.

## 4. Distribution families

### A. Independent continuous Gaussian (null)

Generate independent standard normal X and Y. The population mutual information is zero. This arm measures finite-sample offset and spread under independence; report negative raw estimates rather than hiding them.

### B. Correlated bivariate Gaussian (known positive MI)

Generate standard normal pairs with Pearson correlation ρ in {0.25, 0.50, 0.75}. The population MI in bits is:

`I(X;Y) = -0.5 log2(1-ρ^2)`.

This is the primary quantitative calibration family.

### C. Invertibly transformed Gaussian copula controls

Apply fixed, strictly monotone transformations independently to X and Y from the correlated Gaussian family (for example, exponential to one margin and a monotone logistic map to the other, with numerically stable generation). Mutual information is invariant under one-to-one transformations. This tests sensitivity to marginal shape without changing the population MI. Transform definitions and numerical clipping, if any, must be frozen.

### D. Quantized/tie-heavy stress controls

Quantize the continuous Gaussian observations using predeclared bin widths and/or finite-level rounding. These data are discrete or mixed, so the continuous KSG estimators do not automatically retain the same target or assumptions. Treat this arm as a robustness/stress diagnostic, not as a direct ranking against the continuous-data truth unless the exact discrete joint distribution and its discrete MI are computed and the estimand is explicitly defined.

Include exact duplicate pairs and constructed kth-boundary ties as implementation unit tests, separately from random quantized samples.

## 5. Sample sizes and neighbourhood values

Proposed primary sample sizes: N in {1,200, 3,000}.  
Proposed k values: {3, 10, 25, 50}; omit any k that violates the minimum sample-size requirements of a method.

The k grid deliberately includes the historical k=3 and larger neighbourhoods because earlier diagnostics showed substantial finite-sample dependence on k. Do not select a best k after seeing confirmatory results.

## 6. Replication and randomization

- Pilot: 20 independent replicates per continuous distribution/sample-size cell.
- Confirmatory: at least 100 fresh replicates per continuous distribution/sample-size cell, using seed values disjoint from all pilot seeds.
- Use a single frozen seed manifest shared by all three estimators.
- Generate each observation array once and pass the identical arrays to H, I, II and their independent references.
- Keep the random-number generator family and version in the manifest.
- Do not discard difficult, negative, tied, or high-error replicates. Any numerical failure is logged and counted; report failure rates by method.

## 7. Independent implementation checks

Before statistical calibration, validate each complete algorithm against an independently written reference on small deterministic arrays.

Required fixtures:
1. continuous sample with no ties;
2. exact duplicate observations;
3. kth-neighbour distance tied across multiple observations;
4. different joint neighbours setting the maximum X and maximum Y projections for Type II;
5. points exactly on each marginal boundary;
6. anchor-point inclusion/exclusion fixture;
7. permutation of row order, which must not change the estimate except where the declared tie-breaking convention explicitly makes a result non-unique.

For small N, use an O(N²) pairwise-distance implementation as the reference. It must not call cKDTree or share helper functions with the production implementation. For each observation, compare selected joint-neighbour distances/sets, marginal radii, integer marginal counts, and final raw MI. Exact agreement is expected for integer counts and defined radii; floating-point tolerances must be declared for distances and final arithmetic.

Do not use one implementation as its own oracle. Keep production and reference code paths separate.

## 8. Outcomes

For each estimator, distribution, N and k, report:

- mean raw MI and standard deviation;
- median, interquartile range and selected quantiles;
- signed bias against population MI;
- RMSE and mean absolute error;
- fraction of negative raw estimates;
- mean after non-negative clipping, reported separately;
- clipping-induced change in bias and RMSE;
- numerical failure rate;
- sensitivity to row permutation and tie handling;
- for quantized controls, tie frequency and the explicitly defined discrete target where available.

For continuous null controls, do not describe the mean estimate as a calibrated false-positive rate: an MI estimator is not itself a hypothesis test. If a separate permutation-based test is later added, preregister its statistic, exchangeability assumptions, permutation count, and type-I error analysis separately.

## 9. Analysis plan

Primary comparisons are paired within each generated dataset. Report paired differences in absolute error and squared error between estimators, with uncertainty intervals obtained by resampling replicate-level paired differences. Use a fixed bootstrap procedure and replicate count in the frozen manifest.

Do not compare raw BIC-style quantities or unrelated datasets here; the estimand is mutual information in bits.

Present estimator-by-N-by-k results, not only a pooled average. Distinguish implementation agreement from estimator accuracy. A method may agree exactly with its independent reference and still be statistically biased.

Do not declare a universal winner based on one Gaussian family or one k value. Treat quantized/tie-heavy cases as a separate stress domain.

## 10. Historical archive protection

- The archived v3 JSON and historical recovered source remain immutable.
- No new estimator may overwrite historical (A_c) or the archived 100-member results.
- Any future cosmological estimator must receive a new name/version and its own outputs.
- Do not recompute or reinterpret the historical significance claim using a replacement estimator without a separately documented analysis.
- The study is synthetic calibration only; it does not establish validity on IllustrisTNG, JWST observations, or temporally dependent spatial fields.

## 11. Preregistration gate

Before confirmatory runs, freeze and commit a machine-readable manifest containing:

- exact distribution parameter rows and transformations;
- exact sample sizes and k values;
- exact pilot and confirmatory seed lists;
- generator family/version and data-generation code hash;
- exact Type-I and Type-II equations, neighbour and count conventions, tie policy, self-count convention, native nats and conversion to bits;
- exact historical source hash and raw/clipped diagnostic procedure;
- deterministic fixture arrays and expected outputs;
- bootstrap method, interval level, resample count and primary paired estimands;
- failure and missing-run handling;
- software versions, numerical tolerances and execution command.

The status may be changed from “draft protocol” to “preregistered” only after this manifest exists and is frozen before confirmatory results are inspected.

## 12. Current status

Draft protocol with an initial implementation-and-test scaffold added on 2026-11-29 and updated on 2026-11-30. The module `research/validation/ksg_three_estimator_implementations.py` contains a separate historical-H raw/clipped diagnostic, complete Type-I and Type-II cKDTree implementations, and independent O(N^2) pairwise references for Type I and Type II. The unittest file `tests/test_ksg_three_estimator_implementations.py` covers estimator/reference agreement on frozen continuous samples, Type-II separate projection maxima, permutation invariance, explicit tie rejection without jitter, the historical early return, and units, plus the section-7 deterministic boundary, anchor-inclusion, and Type-I kth-tie fixtures.

**Test execution record (updated 2026-11-30):** the workflow `.github/workflows/ksg-three-estimator-tests.yml` succeeded on the implementation follow-up head `ff66ee4a093c572363723d60b8b52e7dea198b19`: run #9 (event `push`, run id `46381254143`, https://github.com/bordode/cloud9-assembly-index/actions/runs/46381254143) and run #10 (event `pull_request`, run id `46381263463`, https://github.com/bordode/cloud9-assembly-index/actions/runs/46381263463) both concluded `success` on 2026-11-30 at approximately 08:23 UTC. Earlier runs #3 (push, `46316157489`) and #4 (pull_request, `46316164607`) passed on the prior head `1836cc8` on 2026-11-29 at 22:09 UTC; they are retained as historical execution records, not the operative record for the follow-up changes. These results establish only that the tested suite passed on the stated commits. They are not statistical calibration, not a scientific-validity result, and not fully independent verification. No statistical calibration run or new statistical result has been produced. The historical v3 source, archived ensemble, and archived scores remain unchanged. The prior Type-II cKDTree-versus-pairwise cross-check remains a computational agreement result on its tested continuous Gaussian inputs; it is not a replacement for this three-estimator calibration study.

## 13. Implementation checkpoint — 2026-11-29

The first implementation scaffold is committed on the PR branch:

- research/validation/ksg_three_estimator_implementations.py
- tests/test_ksg_three_estimator_implementations.py

The module exposes:

- H: a separate diagnostic transcription of the historical v3 calculation, preserving its k+2 early-return, +1e-12 radius expansion, inclusive marginal ball counts, Type-I-style digamma terms, non-negative clipping, and bits output. It separately reports raw nats, clipped nats, and bits.
- I: complete Algorithm 1, strict marginal inequality, anchor-excluded counts, psi(nx+1) / psi(ny+1), no clipping, and raw nats.
- II: complete Algorithm 2, separate X/Y projection maxima across the k selected joint neighbours, inclusive marginal counts including the anchor, the -1/k correction, no clipping, and raw nats.
- Independent O(N^2) pairwise reference implementations for Type I and Type II that do not call cKDTree.

Tie policy in the new scaffold: no random jitter is applied. Type II rejects a sample if the kth joint-neighbour boundary is tied with the next neighbour, because the selected k-neighbour set is then not unique under the continuous-data definition. The deterministic tie-heavy fixtures test explicit rejection; they are not treated as ordinary continuous calibration samples. Type I uses the strict < predicate directly through the largest representable radius below the kth distance. Duplicate/zero-radius samples are rejected by the continuous estimator implementation and remain a separately labelled stress case.

The Type-II tie check is specifically between the kth and (k+1)th neighbours; ties among neighbours already inside the selected k-set do not by themselves make that set ambiguous.

### Follow-up — 2026-11-30

Response to the 2026-11-30 review note on this PR (verification and documentation follow-up):

1. **Reference-path independence.** The O(N^2) reference arms `brute_force_type_i` and `brute_force_type_ii` no longer share the production helpers `_paired_float64()` and `_validate_k()`: each reference validates its own inputs inline (paired shape, minimum size, finite values, integer k in range), so an error in the production validation path cannot mask a reference-path failure. A unit test enforces this at source level by parsing the module and asserting the reference functions do not reference the production helpers.
2. **Section-7 fixtures added.** New deterministic fixtures with hand-computed integer counts cover: points exactly on each marginal boundary (Type I strict: a point at |dx| = kth radius is excluded; Type II inclusive: a point at |dx| = eps_x is included, and the anchor itself is always counted); an anchor-inclusion/exclusion contrast on the same arrays; and Type-I kth-distance tie behaviour. Each expected count in the fixtures is a literal derived by hand from the section-2 equations and checked against the independent O(N^2) reference, not against the production estimator.
3. **Separate tie policies preserved.** The Type-I reference arm deliberately does not apply Type-II's ambiguous-kth-boundary rejection: Type I succeeds on samples whose kth distance is tied (its estimate depends only on the kth radius value and the strict counts), while Type II rejects the same sample where the k-set becomes ambiguous. The combined wrapper documents that on tied samples only the Type-I arm is callable; neither estimator's policy is applied to the other.
4. **Integration route for this draft PR.** The PR head branch `research/ksg-three-estimator-calibration` targets `audit/null-ensemble-v3-provenance`, which as of 2026-11-30 stands 76 commits ahead of and 44 behind `master` (merge base `70fb2a9`; `master` head `c05314f`). Intended route: land this scaffold and protocol on the audit branch first, because the audit branch is the provenance-scoped review line this protocol belongs to and this PR touches no historical files; once the audit work settles, the audit branch is reconciled with `master` (rebase or merge, decision for the repository owner), or the validation scaffold is moved to a fresh branch rebased on `master` if the audit line is instead kept as a record. The divergence is recorded here so the target branch is a deliberate choice, not an accident of the branch's age.

**Verification status (updated 2026-11-30):** the follow-up implementation head `ff66ee4a093c572363723d60b8b52e7dea198b19` passed the GitHub Actions suite in both push run #9 (`46381254143`) and pull-request run #10 (`46381263463`); see Section 12 for the execution record. This establishes that the tested suite passed on that implementation head only. It does not establish statistical calibration, scientific validity, or fully independent verification. Before preregistration or calibration, the frozen manifest (Section 11), including its deterministic fixture arrays and expected outputs, remains outstanding; the existing Section-7 fixtures do not substitute for that frozen manifest. The prior Type-II 36-case independent cross-check remains a separate, limited computational agreement result, not a substitute for this three-estimator calibration study.

## 14. Primary-paper erratum note

The 2011 erratum to Kraskov et al. (2004), Physical Review E 83, 019903, corrects the proof of Appendix Eq. (A5) concerning a covariance-matrix variational lower-bound statement. The erratum explicitly states that it has no effect on the other results of the paper. It therefore does not change the Type-I and Type-II estimator equations (8) and (9) used here. Record the erratum in the bibliography, but do not imply that it modifies the KSG estimator definitions.


## 15. Manifest freeze candidate — 2026-12-01

A machine-readable candidate has been added at
`research/validation/ksg_three_estimator_calibration_manifest_candidate_2026-12-01.json`.
It records the following design decisions for review:

- Continuous-data grid: independent standard Gaussian; correlated standard Gaussian at rho 0.25, 0.50 and 0.75; and coordinate-wise strictly monotone transformed-Gaussian controls using exp(X) and expit(Y) at the same three correlations.
- Sample sizes N={1,200, 3,000}; k={3, 10, 25, 50}; 20 pilot and 100 confirmatory replicates per distribution/sample-size cell.
- Explicit, disjoint pilot and confirmatory seed lists; PCG64DXSM with NumPy SeedSequence; one generated paired dataset is shared across H, I, II and all k values.
- Quantized stress-only arm at rho=0.50, rounding steps 0.25 and 0.50, 100 replicates per sample-size/step cell. It is not ranked against continuous Gaussian MI and makes no discrete-MI accuracy claim.
- Paired replicate-level absolute-error and squared-error contrasts, 10,000 percentile-bootstrap resamples, 95% intervals, and explicit missing-pair reporting.
- Exact pinned NumPy/SciPy environment, output schema, source hashes, and runtime provenance hashes.

The deterministic runner is
`research/validation/run_ksg_three_estimator_calibration.py`. It permits pilot execution but blocks confirmatory execution unless the manifest status is explicitly `frozen` and the preregistration gate is opened. It records raw and non-negative-diagnostic estimates separately, estimator failures, clipping-induced changes in bias/RMSE, and quantization tie/rejection diagnostics. The frozen runtime target is CPython 3.12.12 on ubuntu-24.04 x86_64, NumPy 2.2.6 and SciPy 1.15.3; these exact requirements are recorded in `research/validation/ksg_calibration_environment.lock` and the workflow runner is pinned to the same OS and Python patch version. The candidate enumerates 1,400 confirmatory paired datasets (16,800 estimator-by-k outputs before failures) and 280 pilot datasets (3,360 outputs before failures).

**Status remains candidate_not_frozen.** The runner and tests have been added to the dedicated workflow. Workflow run #70 (run id `46748304015`) passed on the corrected candidate checkpoint: pinned CPython 3.12.12/NumPy 2.2.6/SciPy 1.15.3 environment installation, compilation, all 11 estimator/reference tests, and all 9 runner tests. The runner tests include a one-cell end-to-end pilot dry run with provenance output, the confirmatory-mode block, and Python `hashlib` verification of the runner, environment lock, output schema and historical-source SHA-256 values. An earlier run #63 (id `46747917653`) correctly failed because the candidate's runner hash did not match the file; the candidate hash was corrected, and run #70 verifies the corrected values. This is a successful code/provenance smoke test, not execution of the full 20-replicate pilot or any confirmatory calibration.

The full pilot was subsequently completed on 2026-12-01; see Section 16 for the artifact identity, counts, descriptive results and limitations. Confirmatory execution remains blocked. The manifest is not preregistered, and this section does not change the status in Sections 11–13. The runner, environment-lock, historical-source and output-schema SHA-256 values are recorded in the candidate manifest and emitted again in each result file. Before freeze, the complete freeze package still requires independent review and explicit approval; pilot results must not be used to tune the confirmatory design post hoc. Historical v3 source, ensemble and scores remain protected.


## 16. Full pilot execution record — 2026-12-01

The predeclared 20-replicate continuous pilot completed successfully in GitHub Actions run [#85](https://github.com/bordode/cloud9-assembly-index/actions/runs/46748712863), run ID `46748712863`, on branch `research/ksg-three-estimator-calibration`, commit `2939283e0cb54250f1c4e45c5831e393d7d63a9b`. The `test` job and the separate `pilot` job both concluded successfully. The pilot artifact is `ksg-three-estimator-pilot-ce4a966d7bf47937d3d5aa014769a45ff6b82166` (artifact ID `15539589990`); its SHA-256 digest reported by GitHub is `00c8afe3d793857c0f8032689fb0ed62593d2a8d5e0d1d8e8d2514cc28d58411`.

The artifact records phase `pilot`, manifest status `candidate_not_frozen`, CPython 3.12.12, NumPy 2.2.6 and SciPy 1.15.3. It contains 3,360 replicate-level estimator outputs and 168 per-cell summaries: 7 distributions × 2 sample sizes × 4 k values × 20 replicates × 3 estimators. All 3,360 estimator outputs completed with status `ok`; no estimator execution failures were recorded in the continuous pilot. Each estimator contributed 1,120 successful outputs. The pilot produced no paired-bootstrap intervals; those are reserved for the confirmatory phase under the currently blocked preregistration gate. The quantized stress arm was not part of this pilot execution.

Descriptive, unweighted averages of the 56 cell-level RMSE values were approximately 0.0387 bits for H, 0.0298 bits for I and 0.0469 bits for II. These averages are summaries of this pilot grid only, not pooled inferential estimates or a universal estimator ranking. The pattern varied by distribution: for example, I had the lowest mean cell RMSE in the independent Gaussian and monotone-transformed controls, while the original correlated Gaussian rho=0.75 arm showed nearly equal average cell RMSE for H and I. The transformed rho=0.75 controls at N=1,200 and larger k values showed comparatively large negative biases for all three estimators. These are descriptive signals for review, not grounds to alter the confirmatory design after seeing pilot outcomes.

The output integrity block records runner SHA-256 `f8a074f48632612012a2fbb2bb9a97974cfae375ab9e758617a926c44c742c90`, environment-lock SHA-256 `6389ac11e9cf38add3de2ef9de34b1db397577293dc742026f79e46421d7baf3`, historical-source SHA-256 `9b88bef15c21b39999d0bbd0d649ce0eb022ba8d409e4718374260e1d2ec8cfd`, and output-schema SHA-256 `9e74133a68beb4ddfeca28a3cc2b5e9bcacf0482f4732ea4114d93ac9693b543`. The artifact manifest hash is `914f636d263b84ea6be25a57f13773e085c6d38d596a86e11e7ab75aa56d0298`. The artifact was downloaded and parsed; its row and summary counts, estimator-specific success counts, and recorded environment were inspected.

**Interpretation boundary:** this is a successful pilot execution and descriptive synthetic calibration output. Twenty replicates per cell are not the confirmatory sample. No inferential conclusion, universal estimator winner, cosmological validation, discovery significance, or validation on IllustrisTNG/JWST follows from it. The manifest remains `candidate_not_frozen`; confirmatory execution remains explicitly blocked pending independent review and authorization. Historical H, archived v3 source, ensemble and scores remain unchanged.

**Workflow cleanup:** after the one-shot pilot completed and its artifact was inspected, the temporary pilot job was removed from `.github/workflows/ksg-three-estimator-tests.yml` and the redundant `.github/workflows/ksg-three-estimator-pilot.yml` was deleted. The regular `test` job remains. The resulting workflow change is recorded in commits `67a61111aea5f74067609fa86d24ae8fe6b34b48` and `8089f7c7e00b66790c70c4a0c0b3f9d0eb7f04c9`. The cleaned workflow passed test-only run #88 (run ID `46781171406`), including the pinned environment, compilation, 11 estimator/reference tests and 9 runner tests. A subsequent test-only run is required after the manifest-fixture linkage added in Section 17.


## 17. Manifest fixture execution linkage — 2026-12-02

A runner test now loads each deterministic fixture directly from the machine-readable candidate manifest and executes the declared Type-I and Type-II implementations against those arrays. It checks the manifest's expected Type-I kth radius and strict marginal counts, and the Type-II projected radii and inclusive counts. For the fixture whose Type-II expected value is a rejection string, the test requires the declared ambiguous kth-neighbour-boundary rejection. This closes the previous gap in which the manifest and unit-test fixtures contained corresponding but separately maintained copies.

The change is test-only and does not alter estimator code, fixture values, pilot outcomes, seed lists, the candidate manifest, or historical files. Commit: `66e662e7e9ec9ba2ac94893318865973af42aeac`.

**Verification:** the new manifest-linked fixture test passed in push run #97 (run ID `46998257210`) and pull-request run #98 (run ID `46998266318`) on commit `ba6304d645b419a738e5094b0e7cc73dd6892ca2`. Both runs completed the pinned environment installation, compilation, estimator/reference tests and runner tests successfully. The runner suite now includes the manifest-linked fixture test. The output-schema test still checks schema structure rather than validating a complete generated output instance against the JSON Schema. Full transitive dependency locking also remains a separate freeze-package review item. The manifest remains `candidate_not_frozen`; confirmatory execution remains blocked.


## 18. Output-schema validation and isolated test environment — 2026-12-02

The runner smoke test now validates its complete generated pilot payload against the declared Draft 2020-12 JSON Schema using `jsonschema.Draft202012Validator`. The schema test also calls `Draft202012Validator.check_schema`, so malformed schema definitions fail the suite rather than passing a JSON-syntax-only check.

The calibration environment lock now pins the scientific runtime and the JSON Schema validator dependency chain by version: NumPy 2.2.6, SciPy 1.15.3, attrs 25.3.0, jsonschema 4.25.1, jsonschema-specifications 2025.9.1, referencing 0.36.2 and rpds-py 0.27.1. The candidate manifest's environment-lock SHA-256 was updated to match the exact lock-file bytes. The existing hash-verification test checks that value.

The schema-validation changes passed push run #107 (run ID `46998626459`) and pull-request run #108 (run ID `46998631917`) on commit `cdf08791c99d8a39490cc7ef342c54142f21e8f4`.

The KSG workflow was then simplified to install only the dedicated calibration lock, rather than first installing the repository-wide application requirements (which include unrelated Flask/Gunicorn dependencies and broad NumPy/SciPy ranges). This isolates the test environment to the pinned calibration stack. Dedicated-workflow runs #109 (push, run ID `46998773289`) and #110 (pull request, run ID `46998783913`) both passed on workflow commit `80da8ccd523c950819e47e46cc5f1d104843330e`. After the protocol record was updated, runs #111 (push, run ID `46998847015`) and #112 (pull request, run ID `46998857444`) also passed on commit `8b08b6385fe2fe29898e6787f2a11c0dbaf333ed`.

**Remaining reproducibility qualification:** package versions are pinned, including the Python-level dependency chain used by these tests, but wheel/artifact hashes are not pinned. The workflow uses the specified Ubuntu runner image and exact CPython patch version; this is not a hermetic, container-digest-pinned build. Independent review must decide whether artifact-hash and runner-image pinning are necessary before freeze. Manifest status remains `candidate_not_frozen`; confirmatory execution remains blocked.

## 19. Paired-bootstrap availability audit and output contract — 2026-12-05

The confirmatory paired-analysis runner now retains each estimator's replicate-level outcome, including failures, rather than retaining only successful numeric values. For each H/I, H/II and I/II contrast, it computes bootstrap differences only from replicates for which both estimators returned status `ok`. It does not impute missing estimates or treat failed outputs as numeric values.

Each paired-bootstrap record now reports the total number of candidate pairs, complete pairs used, unavailable pairs, first-estimator-only failures, second-estimator-only failures, both-estimator failures, and failure reasons by estimator. The availability audit is repeated on the corresponding absolute-error and squared-error records so each reported interval carries its own complete availability context. The helper test exercises all four pair states and checks failure-reason attribution. Changes are in commits `ca2d0d70df86213bed1f066b933c734c4704ef0f` and `7b9fd1b472bd6a5e0d49e91801bbdadc97177163`.

The output JSON Schema now specifies the required fields and types for each paired-bootstrap record, including nullable estimates and interval bounds when no complete pairs exist, and the structured failure-reason map. The schema test validates a representative confirmatory record and rejects a record missing its unavailable-pair count. The `paired_bootstrap` property is not globally required because the separate stress-phase payload does not contain bootstrap results; when the property is present, each record must satisfy the stricter schema. The manifest's `output_schema_sha256` was updated to the exact revised schema bytes. Related commits: `b9e5572f2be16521b66a0be05de55946dd87e5b4`, `9e51fe343db661324426f586ac140e1cac60f019`, and `c1f665115bbb35749a923329e855898dd1a416cf`.

The paired-audit implementation passed push run #120 and pull-request run #121 on commit `f6672e716267c1db5756824cd9fdf2c31df6ceb7`. After the structured paired-bootstrap schema, schema test, manifest hash and this protocol record were committed, push run #132 (ID `47583628588`) and pull-request runs #133 (ID `47583632985`) and #134 (ID `47583652675`) all passed on commit `fd93650130986446b3518cea4ee47c48fb787c3b`. Each completed pinned-environment installation, compilation, estimator implementation tests and calibration runner tests.

**Remaining freeze qualifications:** the candidate remains `candidate_not_frozen`; `confirmatory_runs_allowed` remains false. No independent review is recorded on PR #46 as of this update. The Python package versions are pinned, but wheel/artifact hashes are not; the workflow uses the `ubuntu-24.04` hosted-runner label rather than a digest-pinned hermetic image. Independent reviewers must decide whether those additional controls are required. No confirmatory execution, preregistration, freeze or scientific claim is authorized by these implementation and schema checks.

## 20. Workflow action pinning and verification — 2026-12-07

The KSG calibration workflow now references the GitHub Actions by full commit SHA rather than movable major-version tags:

- `actions/checkout`: `11d5960a326750d5838078e36cf38b85af677262` (v4 tag target retrieved from the upstream repository when pinned).
- `actions/setup-python`: `a26af69be951a213d495a4c3e4e4022e16d87065` (v5 tag target retrieved from the upstream repository when pinned).

The workflow change was committed as `47b56801b40a7e5e6179fe88bc38389aaa1ed65d`. Both workflow events passed on this exact commit:
- Push run #139, ID `47950809926`.
- Pull-request run #140, ID `47950821148`.

Each run completed environment setup, dependency installation, compilation, all three-estimator implementation tests, and calibration runner tests successfully.

Scope and limits:
- Pinning these two actions prevents their references from silently following later changes to the v4/v5 tags; it does not make the GitHub-hosted runner hermetic.
- The workflow still uses the mutable `ubuntu-24.04` hosted-runner label.
- The scientific and JSON Schema dependency versions remain exact-pinned, but wheel hashes are not yet recorded and `pip --require-hashes` is not enabled.
- No container image digest is specified.
- No independent review has been received.

The candidate remains `candidate_not_frozen`; confirmatory runs remain blocked. This infrastructure hardening does not change estimator definitions, statistical design, pilot results, or scientific interpretation.

## 21. Workflow token minimization — 2026-12-07

The KSG calibration workflow has been further restricted to the minimum repository permission needed for its current tasks:

- Workflow-level permissions explicitly set to `contents: read`.
- The pinned `actions/checkout` step sets `persist-credentials: false`, so the checkout token is not retained in local Git configuration after checkout.
- No workflow step currently writes repository contents, publishes packages, deploys, or creates releases; write permissions are unnecessary for this test workflow.

The change was committed as `35f24d84e3057aac5f633d9ddafa1cdcb5d931d5`. Both events passed on that exact commit:
- Push run #144, ID `47952951263`.
- Pull-request run #145, ID `47952960249`.

Both completed checkout, Python setup, dependency installation, compilation, estimator implementation tests and calibration runner tests successfully.

Scope and limits:
- This reduces the workflow token's repository permissions and avoids persisting checkout credentials; it does not pin the GitHub-hosted runner image.
- Dependency versions remain exact-pinned, but package artifact hashes are not yet pinned. A hash lock must be generated from verified package artifacts for the declared CPython 3.12.12 / Ubuntu 24.04 x86_64 target; hashes must not be guessed or copied without artifact verification.
- No independent review has been received.

The candidate remains `candidate_not_frozen`; confirmatory runs remain blocked. These workflow security controls do not alter estimator definitions, statistical design, pilot results, or scientific interpretation.
