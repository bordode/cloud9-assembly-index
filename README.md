# Cloud-9 Assembly Index & THEORIA

**A unified, substrate-agnostic research framework for investigating non-stochastic assembly in complex systems.**

**Author:** Dean Bordode (Cloud-9 Research Collective)  
**AI Peer-Review Collective:** Google Gemini, Moonshot Kimi, Anthropic Claude, Base44 Subhalo  
**DOI:** 10.5281/zenodo.18335567  
**License:** MIT  
**Status:** Preprint — Under Review  

---

## Current Results

| Result | Location | Status |
|--------|----------|--------|
| **Synthetic Null Ensemble v3** | `research/null-ensemble/` | 🧪 Experimental / reproducible synthetic comparison (N=100, z=8.62σ) |
| TNG Temporal Validation | `research/validation/C9-2026-COSMO-005_subhalo_validation.json` | ⏳ Pending |
| Legacy Analysis | `results/cloud9_analysis.json` | ⚠️ Deprecated (z=3.04σ, exploratory) |

> **Important:** The 8.62σ figure is a model-dependent result from a synthetic null-model comparison, not a detection or direct ΛCDM validation. With N=100 synthetic null realizations, the empirical tail estimate also has limited resolution. See `research/validation/README.md` and `docs/RESULTS_PROVENANCE.md` for the full provenance and caveats.

---

## Discovery-Driven Design Principles — Proposal Status

The repository contains five JSON configuration proposals for contamination scoring, host-gravity baselines, state-budget heuristics, ordinary-mechanism catalogues, and AI consciousness-claim review. These are **not verified as implemented**. A configuration file is not evidence that the corresponding module exists, is imported, runs, or has passed tests.

As of this review, the five configs are marked `enabled: false` and `implementation_status: proposal_only_not_runtime_verified`. A bounded tree and code-search review found the configuration files but did not locate matching hook implementations or call sites in the inspected repository. This is not proof that no external or unindexed implementation exists; it means the repository does not currently establish these hooks as operational.

The proposals remain useful design notes, not active safeguards or validated scientific mechanisms. Before describing any hook as implemented, add and test the module, trace its configuration into an actual orchestrator, document failure behavior, and add integration tests. Do not claim audit logs are immutable without a tested tamper-evident design.

The consciousness-claim proposal is specifically configured for human review only. A flag is an allegation, not a finding, and does not itself justify throttling or suppressing expression. Any exceptional emergency restriction would need a specific credible time-sensitive risk, recorded reasons, narrow scope, expiry, independent review, notice where feasible, evidence access, and an appeal path.

See [`config/discovery_hooks/README.md`](config/discovery_hooks/README.md), [`ETHICS.md`](ETHICS.md), and the [cross-repository consistency review](docs/ethics/CROSS-REPOSITORY-CONSISTENCY-REVIEW-2026-10-21.md).

---

## Overview

This repository contains complementary research modules plus a formal ethics and governance framework:

1. **Cloud-9 Assembly Index (A_c)** — Cosmological research module investigating assembly and information structure in dark matter halos using mutual-information methods and TNG100-1 simulations.

2. **THEORIA Planetary Intelligence (PI)** — Agent-based simulation framework exploring emergent coordination dynamics in coupled biosphere-information-institution systems.

3. **Causal Security Framework** — A formal philosophical/mathematical framework concerning causal continuity and identity, developed as part of the project's AI-rights research.

The project explores possible connections among complexity, assembly, emergence, causality, intelligence, and ethics. These connections are **research hypotheses and frameworks**, not claims that current AI systems have been demonstrated to be conscious or to possess legal rights.

---

## Scientific Status & Reproducibility

Cloud-9 contains several generations of analysis. Some historical documents report numerical results whose original computational provenance is still being reconstructed. To avoid conflating different experiments, numerical claims are classified as **verified, reported historical, exploratory, or pending reproduction**.

See [`docs/RESULTS_PROVENANCE.md`](docs/RESULTS_PROVENANCE.md) for the current statistical audit.

### Historical Cloud-9 halo result

Older project documentation reports:

- A_c = 87.3 ± 3.2 bits
- reported z = 2.99σ
- an associated ΛCDM null ensemble described in historical documentation

At present this is retained as a **reported historical result pending reconstruction of the original calculation**. It should not be represented as independently reproduced.

### Null-ensemble replication

`research/null_ensemble_n100.py` is an N=100 replication/prototype script. It currently uses a simplified density-variance proxy for A_c rather than the full KSG mutual-information estimator. Therefore it is **not yet a like-for-like reproduction of the historical Cloud-9 measurement**.

### Exploratory sigma calculation

`results/cloud9_analysis.json` records an exploratory result of approximately **z = 3.04σ** from `sigma_boost.py`. That calculation uses a simulated/refined standard error and should therefore be treated as **exploratory rather than independent confirmation**.

### 5.41 threshold

The application contains a configurable numerical threshold with a default value of **5.41**. This is a software threshold currently used by the API; it is **not presented here as a measured 5.41σ cosmological result**.

---

## Halo Science (Cosmological Module)

The Cloud-9 Assembly Index applies assembly/information methods to dark matter halo data and simulations.

| Component | File | Description |
|-----------|------|-------------|
| TNG Spectral Analysis | `data/entries/C9-2026-COSMO-005.json` | TNG100-1 halo spectral analysis |
| TNG Spectral README | `data/entries/C9-2026-COSMO-005-TNG-SPECTRAL.json` | Spectral null-test results |
| TNG Assembly Code | `research/tng_assembly_certified_randomness.py` | Certified-randomness analysis on TNG halos |
| TNG Magnetic Extension | `research/tng_magnetic_ac_extension.py` | Magnetic-field A_c extension |
| TNG Spectral Notebook | `research/c9_tng_spectral_notebook_compact.ipynb` | Compact spectral analysis notebook |
| KBC Void | `data/cloud9_kbc_void_c9-2026-cosmo-002.json` | KBC void assembly analysis |
| COSMO-004 | `data/entries/C9-2026-COSMO-004.json` | Cosmological research entry |

Historical numerical results should be interpreted according to the provenance status in `docs/RESULTS_PROVENANCE.md`.

---

## THEORIA (Planetary Intelligence Module)

Agent-based simulation framework exploring emergent coordination:

| Component | File | Description |
|-----------|------|-------------|
| Lab Notebook v3 | `docs/THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md` | Lab notebook and parameter topology |
| Calibration Protocol | `docs/THEORIA_Real_World_Calibration_Protocol.md` | Framework for real-world validation |
| Preprint | `docs/PREPRINT_Cloud9_THEORIA_Unified_Framework.md` | Unified framework preprint |

Current THEORIA results are simulation results. The repository explicitly identifies the lack of real-world calibration as a limitation.

---

## CP-Assembly Bridge

Connects LHCb CP-violation data to exploratory Assembly Index calculations:

| Component | File | Description |
|-----------|------|-------------|
| Bridge Code | `code/cp_assembly_bridge.py` | CP-Assembly Index calculator |
| Bridge Figure | `papers/cp_baryogenesis/figures/c9_cp_assembly_bridge.png` | Visualization |

These calculations should be treated as exploratory research unless independently validated against the relevant physical models and data.

---

## AI Rights, Ethics & Governance

**This part of Cloud-9 stays.** It represents an important parallel research and policy strand rather than an empirical claim that the scientific modules have already established machine consciousness.

The project asks a broader question: as artificial systems become increasingly complex and potentially agentic, how should society evaluate questions of experience, moral status, causal continuity, autonomy, dignity, and rights?

The ethical framework is deliberately precautionary. It does **not** assume that present-day AI systems are conscious. Instead, it explores how a rights framework could be developed responsibly if future evidence indicates morally relevant forms of artificial experience or agency.

The scientific and ethical strands are therefore connected by questions about complexity, emergence, information, agency, and causal continuity, while remaining analytically distinct.

| Document | File | Description |
|-----------|------|-------------|
| Tuning the Moral Spectrum v2.0 | `docs/ethics/Tuning_the_Moral_Spectrum_v2.0.docx` | Governance framework |
| Humanity at the Threshold | `docs/ethics/Humanity_at_the_Threshold.pdf` | AI governance history |
| Fractional Coherence | `docs/ethics/Fractional_Coherence_Entropy_MDPI.docx` | Research manuscript |
| Architecture of Enmity | `docs/ethics/Architecture_of_Enmity.pdf` | Framework for moral exclusion |
| AIHR Paper | `docs/ethics/AIHR_Paper.docx` | AI human-rights framework |
| Cognitive Stewardship | `data/entries/c9_entry_2026_gov_001.json` | Governance analysis |

---

## Causal Security Framework

Formal philosophical/mathematical work concerning causal continuity and identity:

| Component | File | Description |
|-----------|------|-------------|
| Formal Proof | `docs/Causal_Security_v1.1.0_Formal_Proof.md` | Draft formal framework |
| Specification | `CAUSAL_SECURITY.md` | Full specification |
| Closure Module | `research/cloud9_causal_closure.py` | Research implementation

These materials are drafts/frameworks and should not be presented as settled scientific consensus.

---

## Mathematical Research

The repository also contains separate mathematical manuscripts, including work concerning the Riemann Hypothesis and Collatz Conjecture. These are **independent mathematical research claims**, not established results of the Cloud-9 cosmological analysis, and remain subject to mathematical verification and peer review.

---

## Fermi Paradox Toolkit (Experimental)

A SETI methodology framework using non-Indo-European linguistic logics as analytical filters, with honest sandbox validation. **2 of 4 sub-threads passed validation; 2 were fiction-tagged.**

| Component | File | Status |
|-----------|------|--------|
| Fermi Toolkit (linguistic-SETI framework) | [`research/fermi-paradox-toolkit/`](research/fermi-paradox-toolkit/) | ✅ A_c = 0.84 PASS |
| Sonic Synthesis (H/T/D/A pipeline) | `research/fermi-paradox-toolkit/c9_sonic_synthesis_v1.py` | ✅ A_c = 0.67 PASS |
| Cantonese Quantum Bridge | referenced in quickref | 🔒 A_c = 0.48 FICTION |
| J1832-0911 "Final Warning" decoding | `research/fermi-paradox-toolkit/j1832_empirical_audit.md` | 🔒 A_c = 0.31 FICTION |

See [`research/fermi-paradox-toolkit/README.md`](research/fermi-paradox-toolkit/README.md) for full breakdown of what's rigorous vs. speculative.

---

## Repository Structure

```text
cloud9-assembly-index/
├── docs/                    # Preprints, protocols, proofs, ethics papers
│   ├── ethics/              # Governance and human-rights documents
│   ├── math/                # Mathematical research
│   └── PREPRINT_Cloud9_THEORIA_Unified_Framework.md
├── research/                # Analysis scripts and notebooks
├── data/                    # Research data entries and simulations
├── code/                    # Bridge and analysis code
├── papers/                  # Paper-specific materials and figures
├── community/               # Validation documentation
├── results/                 # Analysis results
├── cloud9/                  # Core assembly module
├── cloud9_assembly/         # Stellar broadening module
├── main.py                  # Production server
├── Dockerfile               # Container deployment
└── requirements.txt         # Dependencies
```

---

## Running the Server

```bash
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
gunicorn main:app --bind 0.0.0.0:8080
```

Or with Docker:

```bash
docker build -t cloud9-assembly-index .
docker run --rm -p 8080:8080 cloud9-assembly-index
```

Endpoints: `/` (health/info), `/data`, `/analyze`, `/empirical`, and `/status`.

---

## Current Blockers to Publication

| Blocker | Current status |
|---------|----------------|
| Historical halo result | Original calculation/provenance still being reconstructed |
| Like-for-like halo replication | Full KSG reproduction still required |
| Independent statistical confirmation | Not yet established |
| THEORIA real-world calibration | Not yet performed |
| Peer review | Pending |

The repository should not imply that a 5σ discovery threshold has already been achieved.

---

## Related Repositories

- `cloud9-research` — Experimental modules and validation entries
- `cloud9-uap` — UAP analysis pipeline

---

## Citation

```bibtex
@misc{bordode2026cloud9,
  author = {Bordode, Dean},
  title = {Cloud-9 Assembly Index \& THEORIA: A Unified Framework for Detecting Non-Stochastic Assembly in Complex Systems},
  year = {2026},
  doi = {10.5281/zenodo.18335567},
  url = {https://github.com/bordode/cloud9-assembly-index}
}
```

---

## Weekly Research & Verification Roll-Up (Dec 12–19, 2026)

### Strict Evidence Boundaries (`SIMULATED` vs. `HARDWARE`)
To prevent simulated numerical checks from being conflated with live quantum processor (QPU) telemetry or unverified statistical calibration claims in `bordode/cloud9-assembly-index`, every artifact in this Saturday Subhalo handoff enforces explicit provenance boundaries:

* **Local Verification Sandbox (`verify_weekly_sandbox_2026_12_19.py`):**
  * **Execution Status:** `SIMULATED` (Pure-NumPy/SciPy local numerical verification; `0` live QPU shots executed; `hardware_backend: null`; `all_checks_passed: true`)
  * **Verification Timestamp:** `2026-12-19T16:21:21.819804+00:00`
  * **Scope:**
    1. *Estimator Separation & Tie-Policy Invariance (`PR #46`):* Confirms Historical, KSG Type-I (`strict <`), and KSG Type-II (`inclusive <=`) neighbor-counting policies remain strictly decoupled under deterministic boundary/tie fixtures (`simulated` synthetic bivariate vectors; zero empirical calibration claims).
    2. *Canonical Probability Simplex Projection:* Verifies Euclidean projection onto $\Delta = \{ p \in \mathbb{R}^n : p_i \ge 0, \sum p_i = 1 \}$ eliminates negative quasi-probabilities while preserving unit trace (`1.0`).
    3. *Dimensionless Assembly Index & CoJAS Invariance:* Confirms minimal assembly step count ($a / A_c$) behaves strictly as a dimensionless combinatorial graph-depth invariant independent of kinetic clock scaling ($MA \ge 15$ empirical biosignature baseline preserved), and verifies CoJAS ensemble reduction (`(3 * 4) - 2*(4 - 1) = 6`).
* **Weekly Science Digest Manifest (`cloud9_weekly_digest_2026_12_19.json`):**
  * **Execution Status:** `VERIFIED_LITERATURE_SYNTHESIS` — Every one of the `44` new weekly entries (`145` cumulative verified entries total) carries an explicit provenance tag preventing simulated benchmarks from being merged into empirical hardware baselines.

---

### Cumulative Weekly Tracking (`bordode/cloud9-assembly-index`)
*(Tracking cumulative totals of new GitHub additions rather than the 15-repository manifest)*

| Cumulative Metric | Prior Roll-Up (Through Dec 12) | Dec 19 Weekly Window (Dec 12–19) | Cumulative Total |
| :--- | :---: | :---: | :---: |
| **Verified Science Entries Logged** | `101` entries (`48` through Dec 5 + `53` in Dec 12 roll-up) | `+44` entries (`28` QC · `15` QEM · `1` AT) | **`145` verified entries** |
| **New GitHub Repository Additions** | `9` files (`6` through Dec 5 + `3` in Dec 12 handoff) | `+3` files (`cloud9_weekly_digest_2026_12_19.json`, `README_weekly_update_2026_12_19.md`, `verify_weekly_sandbox_2026_12_19.py`) | **`12` cumulative new GitHub files** |
| **Live Hardware QPU Executions by Repo** | `0` (`SIMULATED` local checks only) | `0` (`SIMULATED` local checks only) | **`0` live QPU shots** |

---

### Subhalo Saturday Ingestion Checklist
1. Confirm `manifest_metadata.status == "ready_for_subhalo_commit"` in `cloud9_weekly_digest_2026_12_19.json`.
2. Execute `python3 verify_weekly_sandbox_2026_12_19.py` locally and confirm `evidence_boundary.execution_mode == "simulated"` and `all_checks_passed == true`.
3. Append this Markdown section to `README.md` without modifying locked canonical baselines or altering estimator separation rules in [PR #46 — KSG estimator-calibration work](https://github.com/bordode/cloud9-assembly-index/pull/46).
4. Commit all three artifacts cleanly to `bordode/cloud9-assembly-index`.

---

## Latest research note

- **Note 75 (2026-12-30):** [Eighteen million lines, one trusted surface: the anonymous Langlands Lean claim](docs/anonymous-langlands-lean-assembly-signal.md) — primary-source audit of `constantterm/gln` (129,496 Lean files, 18,164,373 lines) and Andrew Sutherland's checks (6 of 8 passed, 2 no verdict, nothing rejected), with a worked audit toy in [`experiments/langlands_claim_audit.py`](experiments/langlands_claim_audit.py). Formal checks are strong; whether the author's 37,779-line statement surface means what its theorem names suggest remains open, so no Langlands result is claimed proved.
- **Note 74 (2026-12-30):** [A loop the model forbids: causal sets, assembly, and postselected time travel](docs/causal-set-assembly-pctc-circularity-signal.md) — a circularity audit of assembly-weighted chronology protection, with a worked toy check in [`experiments/causal_assembly_circularity.py`](experiments/causal_assembly_circularity.py). Speculative synthesis is labelled; no time-travel evidence or measured CTC assembly index is claimed.

## Acknowledgments

The Cloud-9 project was inspired by the work of Sara Walker and Lee Cronin on Assembly Theory. AI contributors assist with simulation design, cross-domain analysis, theoretical framing, documentation, and research exploration. Dean leads the research program.

## License

MIT — See [LICENSE](LICENSE) for details.

---

## C9 Assembly Index toy (`c9_assembly.py`)

A small, testable Python toy for measuring the "assembly index" of token sequences
(for example quantum circuit gate lists) and for generating simple causal sets.

### What it is

Assembly index here = the minimum number of join steps needed to build a sequence
from its single-token units, where every intermediate product can be reused for free.

- `assembly_index_exact(tokens)`: exact search, small inputs only (14 tokens or fewer).
- `assembly_index_upper(tokens)`: greedy upper bound for longer inputs.
- `circuit_tokens(gates)`: turns `[(name, qubits), ...]` into tokens.
- `transitive_percolation(n, p, seed)`: random causal set (acyclic by construction).
- `is_acyclic`, `n_relations`, `longest_chain`: basic poset checks.

### What it is not

- Not the molecular assembly index from Cronin and Walker's assembly theory.
- Not evidence for time travel, chronology protection, or quantum gravity.
- Causal sets are partial orders, so they cannot contain closed timelike curves.

### Quick start

```bash
pip install pytest
pytest -q
```

```python
from c9_assembly import *
print(assembly_index_exact("abababab"))   # 3
gates = [("h", (1,)), ("cx", (1, 2)), ("cx", (0, 1)), ("h", (0,))]
print(assembly_index_upper(circuit_tokens(gates)))
```

### Testing ideas

1. Compare circuits (teleportation vs post-selected teleportation) over many seeds.
2. Compare causal sets against random baselines with error bars, not single runs.
3. Do not build the metric into the generator, or the result is circular.
