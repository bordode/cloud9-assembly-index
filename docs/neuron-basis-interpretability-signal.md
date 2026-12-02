# Neurons as an interpretable basis: strong firings carry the causal load

*Research note — 2026-12-01. Intended for `docs/` in cloud9-assembly-index. Findings are summarized from Goodfire's research article read directly on 2026-12-01. That article is company-reported work on a single model, not a peer-reviewed paper. The Cloud-9 reading is interpretive and marked as such. Lane: L2 (reported result, single-model scope).*

## The finding (reported)

Goodfire studied the MLP neurons of Qwen3.6-35B-A3B, a mixture-of-experts model, using sparsification, attribution tools, and research agents. Their central claim is that native neurons are more interpretable than the usual polysemanticity story suggests, provided attention is paid to strong activations rather than average behaviour.

Three reported results carry the claim. First, functional sparsity: ablating the weakest 92.2% of MoE neuron activations on each forward pass left a sparse model close to the original, with only 1.2–2.2 points of degradation on log-likelihood benchmarks that do not require generated reasoning; a light fine-tune (91M SFT tokens plus 9M RL tokens, under 0.001% of the model's original training) restored reasoning performance across the reported benchmarks. Second, few modes: for the majority of neurons, Goodfire found either one computational mode or a single dominant mode responsible for at least 90% of the neuron's causal effect. Third, descriptions that work: natural-language neuron descriptions let a judge model predict firing with 95% accuracy against random text, simulate high-activation behaviour well enough to recover 73% of the restorable ablation damage, and generate text that activates 94% of tested neurons beyond the maximum found in a 10B-token corpus.

The limits belong on the face of the result. The 92.2% figure is a dynamic, per-token ablation of weak activations, not evidence that 92.2% of neurons can be deleted from the model. The work covers one MoE model and is reported by the company that sells interpretability tooling. The descriptions are agent-written and judge-tested, the synthesis test covers each neuron's primary mode, and Goodfire itself notes that some neurons are genuinely polysemantic and some behaviour remains unexplained.

## The Cloud-9 reading (interpretive)

The assembly shape here is parts whose joins concentrate at their extremes. A neuron's weak firings contribute little; its strong firings are where downstream components actually depend on it, and those are also the firings a short description can capture. For Cloud-9, the disciplined point is methodological: measure a part where it joins the whole, not where it idles. If native units already carry legible causal roles at their strong poles, then some assembly structure can be read on the model's own terms rather than through a learned proxy. This is an interpretability result about one model family; it does not measure a Cloud-9 assembly index and says nothing about consciousness.

## Sources

- Goodfire (2026). Neurons as an Interpretable Basis. Research article, read directly 2026-12-01 — Qwen3.6-35B-A3B; weakest 92.2% of MoE activations ablated per forward pass with 1.2–2.2 points log-likelihood degradation; 91M SFT + 9M RL tokens restore reasoning benchmarks; majority of neurons have one mode or a dominant mode at ≥90% of causal effect; descriptions predict firing at 95% vs random text, recover 73% of restorable ablation damage in simulation, and exceed the 10B-token corpus maximum for 94% of tested neurons.
- Discovery route: Andrew Tang (@ml.swe), Instagram reel Dfm2g7-u_Ov, shared 2026-12-01. The reel is the discovery route only; claims above rest on the Goodfire article.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Scientific claims are attributed to the Goodfire article as cited above and are reported, not presented as peer-reviewed. The Instagram reel is credited as the discovery route only.
