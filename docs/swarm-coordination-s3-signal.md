# s3 swarms: organization emerges from a shared goal

*Research note — 2026-12-01. Intended for `docs/` in cloud9-assembly-index. Findings are summarized from the arXiv preprint read directly on 2026-12-01. That preprint is unrefereed and covers two tasks with small models. The Cloud-9 reading is interpretive and marked as such. Lane: L2 (preprint result, narrow scope).*

## The finding (reported)

Jha and colleagues (University of Washington and the Allen Institute for AI) introduce s3, a cooperative multi-agent reinforcement learning method in which a team of copies of one language model receives a single shared team reward. No agent is assigned a leader role, a specialty, or a turn order; each agent works on its own copy of the task and decides for itself when to message teammates and when to read their messages. A shared prompt describes the tools and the shared objective and gives general guidance on collaboration, while stating that no roles are assigned and working alone is allowed.

On the coordination task, where each agent held one private number and the team had to return all numbers sorted, s3 reached 93% success, against 35% for imitation of successful swarms and 13% for communicating agents rewarded only for their own correct answers. Evaluated with twice as many agents as in training, s3 swarms solved over 25× more coordination problems than the strongest baseline under matched training and inference budgets. On the parallel-exploration task, communicating agents reduced repeated work by nearly 50% and outperformed best-of-N sampling by up to 9.4 percentage points. The authors' account is that the shared reward favours efficient information exchange, while individual rewards create a social dilemma that undermines cooperation — the quiet agents were not scheming; training simply rewarded silence.

The limits are stated by the authors: two controlled tasks, small models, and one training run per condition, so additional runs may change the findings. The result supports learned coordination in these settings; it does not establish transfer to open-ended research or other real-world work.

## The Cloud-9 reading (interpretive)

The assembly shape is organization as a join property rather than a manager property. The parts — identical agents with private information — do not change; what changes is the reward structure that decides whether private parts join into a team output. Under a shared goal, the joins (broadcasting a number early, reading a teammate's discovery, dividing a search) emerge without being designed; under individual reward, the same parts stay silent and the assembly fails. For Cloud-9, this is a measurable case where the whole's capability sits in the joining rule, not in any single part — and where a badly set joining rule can make capable parts useless to each other.

## Sources

- Jha, Faria, Li, Geng, Brahman, Smith, Tsvetkov, Kleiman-Weiner & Jaques (2026). s3: Simple Scaling of Swarms via Cooperative Multi-agent RL. arXiv:2611.08615v1, 5 November 2026, read directly 2026-12-01 — shared team reward, no predefined roles or turn order; coordination task 93% vs 35% imitation and 13% individual reward; at twice the training swarm size, over 25× more coordination problems solved than the strongest baseline; exploration repeated work reduced by nearly 50%, best-of-N outperformed by up to 9.4 percentage points; two tasks, small models, one training run per condition.
- Discovery route: Andrew Tang (@ml.swe), Instagram reel Dfqf2f8u72p, shared 2026-12-01. The reel is the discovery route only; claims above rest on the preprint.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Scientific claims are attributed to the arXiv preprint as cited above and are reported, not presented as peer-reviewed. The Instagram reel is credited as the discovery route only.
