# MIRIX-2.0: memory that keeps its records whole

*Research note — 2026-12-02. Intended for `docs/` in cloud9-assembly-index. Findings are summarized from the arXiv preprint read directly on 2026-12-02. The benchmark results are the authors' own and the preprint is unrefereed. The Cloud-9 reading is interpretive and marked as such. Lane: L2 (preprint result, author-reported benchmarks).*

## The finding (reported)

Huang and colleagues present MIRIX-2.0, a multi-agent memory system for LLM agents, in an arXiv preprint submitted 9 November 2026 (arXiv:2611.12068v1). The design separates storage from indexing. Six typed memory agents keep complete records as the system of record, so details survive consolidation. A provenance hypergraph indexes episodic and semantic records with n-ary frames that cite their source rows, so a fact the system uses can be traced back to the record it came from. Retrieval runs under explicit budgets, so the evidence a question inspects does not grow with the history. A component called AutoDream merges duplicate entity anchors outside the write path without rewriting any stored record, and distills task sessions into reusable skills.

The authors report that MIRIX-2.0 is the most accurate of the compared systems on four of five QA benchmarks: 91.4% on LoCoMo and 72.6% on LongMemEval-S, leading the strongest baseline by 14.3 points on the latter; with AutoDream disabled it still gains 31.0 and 22.0 points over HyperMem on single-hop and multi-hop document QA, and answers faster than HyperMem on all five timed benchmarks. As procedural memory it yields the highest mean success among compared memory methods on ALFWorld and WebShop and reaches 49.2% on MetaClaw-Bench. It needs no fine-tuning, runs with closed and open models, and its code is public. These are the authors' runs against their chosen baselines; no independent reproduction is reported in the preprint.

## The Cloud-9 reading (interpretive)

The assembly shape is memory as joined records rather than rewritten summaries. The parts — complete typed records — are never edited by consolidation; what gets built on top is an index whose frames cite their rows, and merges happen at the level of anchors, not evidence. For Cloud-9, this is a measurable case for a provenance-first joining rule: keep the parts whole, let the joins carry the organization, and let every assembled fact name the parts it was assembled from. The reported gains suggest the discipline is not only safer but faster — the whole works better because the parts were not dissolved to make it.

## Sources

- Huang, Zhang, Nan, Xia & Wang (2026). MIRIX-2.0: Multi-Agent Memory System. arXiv:2611.12068v1, 9 November 2026, read directly 2026-12-02 — six typed memory agents; complete records as system of record; provenance hypergraph with n-ary frames citing source rows; budgeted retrieval; AutoDream merges duplicate anchors without rewriting records; 91.4% LoCoMo, 72.6% LongMemEval-S; no fine-tuning; code public.
- Discovery route: @dankaipapers, Instagram reel Df0rGjPBDy9, shared 2026-12-02. The reel is the discovery route only; claims above rest on the preprint.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Scientific claims are attributed to the arXiv preprint as cited above and are reported, not presented as peer-reviewed. The Instagram reel is credited as the discovery route only.
