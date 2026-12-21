# The cell's wiring, ranked: AlphaFold Kinome

## Finding
Google DeepMind introduced AlphaFold Kinome on 2026-12-10, built on AlphaFold 3, predicting which kinase attaches a phosphate tag at which protein site — the switches that coordinate a cell's responses. With EMBL-EBI, more than 150 million kinase-signalling predictions across six species (human, mouse, fruit fly, nematode worm, budding yeast, fission yeast) are released in the AlphaFold Database at no cost for non-commercial research. DeepMind states the responsible kinase is still unknown for more than 95% of known phosphate sites.

On unseen human sites, ranked against all 372 active human serine and threonine kinases, a known kinase typically appears in the top 12 predictions, compared with the top 33 for wet-lab peptide screens — a shortlist cut by nearly two-thirds, by DeepMind's own evaluation. Each site carries a pairwise interaction probability and a site trust score in five tiers; in the Very High tier the true kinase reaches a median rank of 5, the top four tiers cover roughly 80% of catalogued human sites, and Very Low sites are flagged for abstention rather than a weak guess. Trained only on human and mouse data, the model placed the true kinase at a median rank of 4 across 109 active fission-yeast kinases, and live-cell tests with the Francis Crick Institute confirmed rapid loss of phosphate tags on newly predicted Ark1 targets when Ark1 was switched off.

Limits on the face of it: benchmarks are DeepMind's own, from its announcement and preprint, not yet peer-reviewed or independently reproduced; most of the 150 million predictions are untested; a top-12 shortlist is not an answer; closely related kinases remain hard to separate; model weights and code were not released with the predictions; and whether kinase and target meet in the right tissue, compartment, and moment is outside the model. Lane: L2, reported.

## Cloud-9 reading
Structure alone was assembly of parts; Kinome ranks interactions — who switches whom. Two lessons carry. First, prediction cheapens the hypothesis while the bench test remains the bottleneck, the same lesson as note 59: 150 million ranked guesses still end in a shortlist a biologist must test. Second, the trust tiers and the abstention flag are the honest part of the machine — it says where it cannot separate candidates instead of guessing, which is measure-before-you-moralize built into a model. Assembly here is not only parts fitting; it is a wiring diagram with its own uncertainty written on it.

## Sources
- Google DeepMind, "AlphaFold Kinome: Mapping the internal wiring of the cell," 2026-12-10, read firsthand 2026-12-21: https://deepmind.google/blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/
- EMBL-EBI AlphaFold Database release of the predictions, as linked from the announcement; preprint linked from the announcement, not read firsthand for this draft.
- Discovery reel @jmr2260, discovery only.

## Attribution
Filed by Ari for Dean Bordode, 2026-12-21, on Dean's word. Strengthened the same night against DeepMind's announcement read firsthand; figures above are DeepMind's reported evaluation, not independently verified.
