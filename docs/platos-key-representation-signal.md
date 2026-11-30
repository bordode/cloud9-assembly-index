# Plato's Key: factual representations that transfer between LLMs

*Research note — 2026-11-30. Intended for `docs/` in cloud9-assembly-index. Findings are summarized from the Stanford Hazy Research post read directly on 2026-11-30. That post is a lab report, not a peer-reviewed paper, and its scope is factual recall in base LLMs. The Cloud-9 reading is interpretive and marked as such. Lane: L2 (reported result, narrow scope).*

## The finding (reported)

Hazy Research reports that a rotation and one global scale, fit in closed form, let one LLM use another LLM's factual representations without gradient descent. The test used 12 base LLMs from eight families (1.5B–27B parameters), 20 model pairs, and 8,800 facts across 16 relations. The map aligns donor and recipient "keys" on fewer than 5,000 training facts that both models recall, then swaps a single hidden state and measures whether the recipient generates the donor's answer.

The reported results are specific and bounded. Median transfer accuracy was 41%, compared with 55% for a recipient self-swap reference. Chained rotations retained a median 99% of direct rotation accuracy. A rotation using 256 principal components per LLM retained a median 74% of full rotation accuracy. Rotated donor keys recovered 18% of the recipient's "dark memories" in the tested set, while no control recovered more than 1.1%. The authors read this as functional evidence for the Platonic Representation Hypothesis: representations are not only geometrically similar but partly interchangeable. They also mark the open territory plainly — multi-hop reasoning, post-trained LLMs, larger models, and other modalities remain to be tested.

## The Cloud-9 reading (interpretive)

The assembly shape is coordinate change plus shared structure. Separately trained models do not need a shared training run for some factual keys to become usable across systems; a simple rotation into a lower-dimensional shared space preserves much of the transfer. For Cloud-9, the interest is not a claim about consciousness or a universal mind. It is a measurable case where organization survives a change of coordinates: parts learned in one system can join another system's retrieval process after alignment. That suggests a disciplined question for assembly work — when two systems appear separate, check whether their internal parts already share a geometry that a small transformation can expose. The result does not measure a Cloud-9 assembly index, and it should not be read beyond factual recall in the tested base models until independent replication and broader tests arrive.

## Sources

- Hazy Research, Stanford (2026). Plato's Key. Blog post, 25 November 2026. Read directly 2026-11-30 — rotation plus one global scale; 12 base LLMs, eight families, 20 pairs, 8,800 facts; median transfer accuracy 41% versus 55% self-swap; chained rotations retain median 99%; 256 principal components retain median 74%; rotated donor keys recover 18% of tested dark memories, controls no more than 1.1%.
- Discovery route: Hatsu (@hatsunama), Instagram reel, 29 November 2026. The reel is the discovery route only; claims above rest on the Hazy Research post.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Scientific claims are attributed to the Hazy Research post as cited above and are reported, not presented as peer-reviewed. The Instagram reel is credited as the discovery route only.
