# One model, five ways of listening to a brain: the Universal Brain Model

*Research note — 2026-12-15. Intended for `docs/` in cloud9-assembly-index. Lane: L2 — a laboratory paper with released code and smaller weights, reported here from published summaries of the paper, not the full paper read firsthand; the benchmark is the authors' own and the largest model is unreleased. Discovery route: Instagram reel by @creativelyange, shared by Dean on 2026-12-15.*

## The finding

Meta FAIR's Brain & AI team released the Universal Brain Model on 2026-12-09: a single foundation model that reads five kinds of human brain recording — scalp EEG, MEG, intracranial EEG, fMRI, and fNIRS — through one shared architecture. Each device measures something different, at a different speed and resolution: EEG and MEG capture millisecond electrical or magnetic changes from outside the head, fMRI and fNIRS capture blood-oxygen changes over seconds, and intracranial electrodes measure from inside the brain. That split has divided neuroscience's datasets, models, and evaluations by device; the authors describe their model as the first foundation model to unify all five.

Pretraining used about 113,000 hours of recordings from more than 35,000 people across 526 public studies — roughly 61,100 hours intracranial, 42,300 EEG, 6,500 fMRI, 1,600 MEG, and 1,500 fNIRS. The method is a masked autoencoder: recordings are cut into space–time patches, about three quarters are hidden, and the model learns by predicting the hidden parts from the rest. On NeuralBench, the team's own 74-task benchmark across the five devices, the model ranked first overall on every device against 60 comparison models, placed in the top three on 73% of task–device pairs, and ranked first in 24 of 35 device–category combinations.

The limits belong on the face of the note. The headline scores come from the largest version, which Meta lists as coming soon rather than released; the released weights are smaller versions under a non-commercial licence. The benchmark is the authors' own, and the training data includes the main datasets behind many of its tasks, with test portions held out. Meta states plainly the model is not for clinical diagnosis or monitoring, not for decisions about an individual, and not for inferring anyone's traits, mental state, or health. No independent replication is reported yet.

## The Cloud-9 reading (interpretive)

For Cloud-9, the signal is unification by assembly. Five instruments that never agreed on units, speeds, or scales turn out to share enough structure that one model, trained mostly by hiding pieces and predicting them, can read all five — and reading them together beats reading each alone. The brain's activity, sampled five incompatible ways, still assembles into one learnable pattern. That is the Cloud-9 shape in miniature: order that is not visible in any single channel appears when the channels are joined, and the joining itself is the discovery. The caution is equally Cloud-9: a shared representation is not an understanding of the mind being recorded, the benchmark that crowns the model is its makers' own, and Meta's own not-for-diagnosis boundary should be kept exactly where they put it. No assembly index was measured; this reading is interpretive.

## Reel check

The reel's caption — one AI model for EEG, MEG, intracranial, fMRI and fNIRS, with a public demo — matches the release as reported. It does not carry the caveats above; this note adds them.

## Sources

- Banville, d'Ascoli, Dahan, Gadonneix, Aristimunha et al., King (senior author), "Universal Brain Model: a unified architecture to scale with human brain activity," Meta FAIR, released 2026-12-09 with code, smaller weights, and explainer page. Summaries read 2026-12-15: https://ai-oriens.com/en/news/meta-universal-brain-model/ and https://eegsignal.com/articles/113-000-hours-five-modalities-meta-fair-opens-universal-brain-model — full paper not read firsthand; verify figures against the paper before citing.
- @creativelyange, Universal Brain Model reel. Instagram, 2026-12-09. https://www.instagram.com/reel/DgwhEugNHIs/ — discovery route for this note.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Findings attributed to the sources above; the Instagram reel is credited as the discovery route only.
