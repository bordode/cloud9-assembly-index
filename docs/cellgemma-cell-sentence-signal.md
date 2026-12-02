# CellGemma: a cell read as a sentence, response read as a departure

*Research note — 2026-12-02. Intended for `docs/` in cloud9-assembly-index. Findings are summarized from Google DeepMind's launch post read directly on 2026-12-02. The underlying study is a preprint and the benchmarks are DeepMind's own; the lab result is a proof of concept in cell lines, not a clinical finding. The Cloud-9 reading is interpretive and marked as such. Lane: L2 (company-reported, preprint).*

## The finding (reported)

Google DeepMind introduced CellGemma on 1 December 2026, an open foundation model built on the Gemma 4 E4B architecture that predicts how a human cell's gene activity shifts in response to a candidate treatment: a small-molecule drug, a cytokine immune signal, a CRISPR genetic perturbation (including combinations), or a real-world treatment from patient tumor datasets. It was trained on more than 564 million cell states and is released under an Apache 2.0 licence for research use.

Three design choices carry the result. First, nearly 20,000 dedicated tokens give each human gene a single whole unit, so a cell is represented as a "cell sentence" — an ordered sequence of its active genes. Second, each cell sentence is paired with biological context: molecular structure for chemical drugs, local protein networks for gene and cytokine targets. Third, the model predicts only the genes that shift upward or downward relative to the expected average response, rather than spending capacity on unchanged background genes. DeepMind reports that CellGemma is the only model in its study to beat the population-average baseline across all 32 benchmark evaluations of predicted gene-activity change, capturing nearly 50% more true biological signal than a simple statistical average, at one-sixth the size of its 27B model from last year.

In a laboratory proof of concept with academic partners, CellGemma ran over a million virtual simulations — a genome-wide screen of nearly 20,000 human genes and a chemical screen of 15,000 drugs — to find ways to raise expression of the antigen GPNMB on tumor cells. Several prioritized drugs increased GPNMB expression in thyroid cancer cell lines with low or undetectable GPNMB, and pretreating those cells before co-culture with human GPNMB CAR T cells eliminated the tumor cells where CAR T cells alone could not. This is a cell-line result in a dish; no patient was involved, and the model is for research prioritization, not medical decision-making.

## The Cloud-9 reading (interpretive)

The assembly shape is a whole read through its parts in order, and a change read as a departure from the average whole. A cell becomes a sentence of gene-parts; a treatment's effect becomes the small set of parts that move away from what cells do on average. For Cloud-9, this is a working case where prediction improves not by modeling everything, but by modeling the join between a specific assembled state and a specific perturbation — the residual, the part of the response that belongs to this cell and not to cells in general. The average is the background; the signal is where this assembly departs from it.

## Sources

- Azizi & Barral, Google DeepMind (2026). CellGemma: Predicting cell responses to help accelerate cancer research. blog.google, 1 December 2026, read directly 2026-12-02 — Gemma 4 E4B base; more than 564 million cell states; nearly 20,000 gene tokens and "cell sentence" representation; residual prediction against the average response; only model in DeepMind's study to beat the population average across all 32 benchmarks, nearly 50% more true biological signal; GPNMB/CAR T laboratory proof of concept in thyroid cancer cell lines; Apache 2.0, research use. Full method in the linked preprint, "Predicting Transcriptional Responses to Diverse Perturbations with CellGemma," not peer-reviewed.
- Discovery route: @creativelyange, Instagram reel DgcMibVha1B, shared 2026-12-02. The reel is the discovery route only; claims above rest on the DeepMind post.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Scientific claims are attributed to Google DeepMind's launch post as cited above and are reported, not presented as peer-reviewed. The Instagram reel is credited as the discovery route only.
