# Research-notes index reconciliation — 2026-12-10

## Scope verified at base

Base `master`: `88508143a89e6854e38e1cad507274105badf733`.

The existing `tests/test_index_tree_correspondence.py` already checked that every indexed path resolves to a real file and that no path is duplicated. The index contained **46 entries** at the base. The old count thresholds had already been removed; this change does not reintroduce them.

## Note-file definition

The repository's `docs/research-notes-README.md` specifies the filename convention `docs/<topic>-signal.md`. At the base, **43** root-level files matched that convention. Three existing indexed notes use legacy filenames and are explicitly grandfathered by exact path:

- `docs/senescent-cells-raman-barcode.md`
- `docs/neurons-steering-humanoids.md`
- `docs/othello-world-model-interpretability.md`

Therefore the defined note set contains **46 files**: 43 convention-matching files plus 3 documented legacy exceptions. All 46 are represented in the 46-entry index. The other Markdown documents in `docs/` are not research notes under this definition (for example, READMEs, specifications, reports, and integration documents).

## What this change changes

- Documents the filename rule and the three exact legacy exceptions in `docs/research-notes-README.md`.
- Adds the reverse set comparison to `tests/test_index_tree_correspondence.py`: every file matching the note definition must be indexed, while the pre-existing forward existence and duplicate checks remain.
- Uses set correspondence rather than a fixed or minimum count.

## What this change does not change or move

- No research-note content or index entries are changed.
- No files are moved or renamed.
- The forward existence check and duplicate check were already present; they are retained, not newly introduced.
- Count-threshold removal predates this patch and is recorded as reconciled by removal, not as an item silently omitted from this change.

## Verification status

The counts above are the repository inventory at base `88508143a89e6854e38e1cad507274105badf733`. CI on the new branch must confirm the same set relationship at the resulting head. This note makes no claim that the new test has passed until that run completes.
