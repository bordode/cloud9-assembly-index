# EgoHome: the hand-action gap in learning from human video

*Research note — 2026-12-11. Summarized from Dohmann et al., "EgoHome: Benchmarking Fine-Grained Egocentric Annotations across Temporal Granularities," arXiv:2612.08218 [cs.CV, cs.AI], submitted December 4, 2026 — abstract read directly at https://arxiv.org/abs/2612.08218 on 2026-12-11; the full paper was not read. Lane: L2 — unrefereed preprint, v1; the benchmark and its scores are the authors' own (Perceptron), and the dataset and evaluation code are publicly released.*

## The finding

Egocentric video — first-person footage of people doing things — is one of the most promising ways to train robots, but only if a model can actually tell what the hands are doing. EgoHome is a new benchmark built to test exactly that: 137 clips of people performing household tasks (about 2 hours total), filmed with a head-mounted camera, with four synchronized annotation types on every video — subtask segments, hand bounding boxes, per-hand actions, and per-hand captions. In total it carries over 400,000 hand boxes (417,912) and about 12,000 temporal segments, 3,351 of them shorter than one second.

The annotation effort is the point as much as the dataset: labelling one minute of video took 116 minutes of human work. To score models fairly, the paper introduces permissible subsegment Dice (PSD), a metric that tolerates differences in how finely an action is broken down — "sweeping the stairs" and "sweeping the top step, sweeping the bottom step" can both count as correct, where a stricter scorer would give the second answer zero.

The results show a clear gap between recognizing a task and understanding the hands that do it. On subtask recognition, Perceptron's own Egocentric model scores 79 out of 100, nearly matching GPT-6 Astra at 80, and much cheaper — about $9 per hour of video against roughly $76. But on individual hand actions, Perceptron scores 42 and GPT-6 Astra 50, and no tested model scores above 50. The paper benchmarks ten configurations spanning frontier vision-language models, agentic annotation harnesses, and a specialist pipeline; eight beat the whole-clip reference-label oracle on subtasks, but among the nine configurations producing hand-action and caption annotations, only two beat the hand-action oracle. Agreement falls off within brief intervals: for GPT-6 Astra at 4 frames per second, hand-caption PSD drops from 0.830 for reference segments lasting at least one second to 0.560 for those shorter than half a second.

## The Cloud-9 reading (interpretive)

For Cloud-9, the signal is granularity. A robot learning from human video has to copy not the chore but the steps — and the steps live at the sub-second scale, where the models' agreement breaks down. Recognizing "washing dishes" is a whole-activity label; assembling the hand movements that wash a dish is a different problem, and it is the one the benchmark shows is still unsolved. The record's grain decides what can be built from it: a coarse record supports a coarse copy, and the fine grain — the tenth-of-a-second hand movement — is where the assembly actually happens.

The annotation cost sharpens the same point. If one minute of video costs 116 minutes of human labelling, the bottleneck for robot learning from human demonstration is not footage but faithful records of what the hands did. That is a Cloud-9 shape: the quality of the record, and the resolution at which it is kept, constrains what can be assembled from it later. The PSD metric is itself a move in this direction — a scorer that accepts that the same action can be cut at different grains, rather than pretending there is one true segmentation.

The limits stay plain. This is an unrefereed preprint, v1, and only the abstract was read directly for this note; the full paper was not read. The benchmark and its scores are the authors' own evaluation — Perceptron benchmarking its own model against frontier systems on its own benchmark — so the near-parity on subtasks and the cost advantage should be read as the authors' report, not an independent comparison. GPT-6 Astra is named as reported by the authors and the reel. No assembly index was measured, and the Cloud-9 reading above is interpretive.

## Reel check

The Instagram reel (@physicalai.robot, shared by Dean on 2026-12-11) presents the benchmark accurately as far as the abstract and the Perceptron announcement go: 137 clips, over 400,000 hand boxes, 3,351 sub-second segments, the 79-versus-80 subtask scores, the 42-versus-50 hand-action scores, the $9-versus-$76 cost, and the 116-minutes-per-minute annotation effort all match. One stored-description line wrote "GPT-4 Astra" where the caption and the on-screen text say GPT-6 Astra; this draft follows the caption, which matches the authors' reported results.

## Sources

- Dohmann, Sethi, Mundada, Ahmed, Shadunts, Huber, Ith, Pence, Atluri, Priessnitz, Zhan, Guevorguian, Savenkov, Shrivastava, Aghajanyan. "EgoHome: Benchmarking Fine-Grained Egocentric Annotations across Temporal Granularities," arXiv:2612.08218 [cs.CV, cs.AI], submitted December 4, 2026. https://arxiv.org/abs/2612.08218 — abstract read directly, 2026-12-11. Dataset: https://huggingface.co/datasets/PerceptronAI/EgoHome; evaluation code: https://github.com/perceptron-ai-inc/egohome_public_release.
- Perceptron. "EgoHome: A new benchmark for dense, sub-second egocentric understanding." https://www.perceptron.inc/blog/egohome — announcement and results as reported by the authors.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Findings attributed to Dohmann et al., arXiv:2612.08218, abstract read directly. The Instagram reel is credited as the discovery route; its figures were checked against the abstract and the authors' announcement.
