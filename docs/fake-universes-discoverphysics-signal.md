# Fake universes, real humility: DiscoverPhysics tests whether AI can discover laws

*Research note — 2026-12-16. Lane: L2 — reported benchmark results from a preprint, presented at NeurIPS 2026; not peer reviewed beyond that presentation. Basis: Simons Foundation report read firsthand 2026-12-16; the arXiv preprint itself was not read in full.*

## The finding

A team co-led by Carolina Cuesta-Lázaro (Flatiron Institute) and Pavel Izmailov (NYU), with Princeton doctoral students Lindsay Smith and Matt Wiemann leading the preprint, built a game for 16 large language models: 22 simulated worlds, some with laws of physics differing staggeringly from our own, and the models had to work out those laws by running experiments.

Frontier models handled simple gravity-like forces well. An expanding universe stumped many; dark matter and extra dimensions proved harder still, though those theories are well documented. Even the best of the first batch, Claude Opus 4.7, succeeded with only half of the 22 worlds, and only 26 percent on its first try. GPT-5.5 came second with eight worlds solved; nonproprietary models struggled. Models underperformed when key differences — invisible particles, extra dimensions — were hidden from view.

What separated the field was method, not knowledge. Lower-ranked models were bad at picking experiments, verged on overconfidence, and "tended to have confirmation bias" (Izmailov): "Even if the evidence contradicts it, they stick with it." Better models "would determine what data they needed to try and refute their hypotheses" (Wiemann) and adjusted when refuted. In the expanded field presented December 10 at NeurIPS 2026 in Sydney, Claude Fable 5 topped the leaderboard, with Fable 5 and second-place Claude Opus 5.5 each passing nearly three-fourths of worlds — still struggling with extra dimensions and dark matter, Fable's biggest edge coming in a multi-particle world where it designed informative experiments.

## Worked experiment

`experiments/fake_universe_refutation.py` builds a toy fake universe with hidden force law F = 1/r³. A confirmation agent holding the gravity-like prior p=2 tests only at r=1, where every hypothesis predicts the same force, is "confirmed" every round, and never learns. A refutation agent tests where hypotheses disagree (r=2, 0.5, 4) and identifies p=3 at once. It illustrates the reported mechanism — experiment choice, not raw knowledge — in miniature. It is a toy, not a model of any LLM, and measures nothing about the benchmark itself.

## The Cloud-9 reading (interpretive)

For Cloud-9 this is the assembly question turned inward. A system that only runs experiments its current structure already agrees with cannot assemble a new law; it can only re-confirm the old one. Discovery, in these 22 worlds, looked like deliberately seeking the measurement most likely to break your own hypothesis — structure willing to be revised by what it finds. The limits stay plain: these are benchmark results from a preprint, not peer reviewed beyond the NeurIPS presentation; the Simons report was read firsthand, the full preprint was not; model names and scores are as reported December 2026 and will date quickly; and no assembly index was measured. The Cloud-9 reading above is interpretive.

## Sources

- Simons Foundation, "Can AI Models Think Creatively? Scientists Fed Them Fake Universes To Find Out," 2026-12-16. https://www.simonsfoundation.org/news/can-ai-models-think-creatively-scientists-fed-them-fake-universes-to-find-out/ — read firsthand 2026-12-16: 16 LLMs, 22 worlds, Opus 4.7 half/26% first try, GPT-5.5 eight, confirmation bias vs refutation quotes, NeurIPS Dec 10 Fable 5/Opus 5.5 nearly three-fourths.
- Smith, Wiemann et al., DiscoverPhysics preprint, arXiv (linked from the Simons report) — not read in full; cited as the underlying work, presented at NeurIPS 2026, Sydney, December 10, 2026.
- SmartNews share from Dean, 2026-12-16 — the discovery route for this note.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Findings attributed to the sources above.
