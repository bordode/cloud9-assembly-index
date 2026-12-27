# One space for seven signals: NeuroPlato and the assembly of a shared brain representation

*Research note — 2026-12-27. Note 73. Summarized from the NeuroPlato paper (Li, Ye, Wang & Jia, Tsinghua University, arXiv:2612.24909, submitted 2026-12-15) and the project's released model card and repository, read 2026-12-27, via a reel shared by Dean on 2026-12-27. Lane: L2 — a non-peer-reviewed preprint with released code and weights; figures are the authors' own benchmark results, not independently replicated.*

## The finding

NeuroPlato is a foundation model of visual brain activity that puts images and neural recordings into one shared representation space. A single set of weights reads seven kinds of signal across three species: human EEG, MEG, and fMRI; macaque multi-unit activity and local field potentials; mouse spikes and calcium imaging, each through sensor-aware tokenizers. It was pretrained from scratch on millions of trials across 16 datasets (4.4 million human and macaque trials in the paper's corpus; 6.5 million in the released v2). Three tasks run off the same weights: decoding (brain to image), encoding (image to predicted brain response), and conversion (one recording into another, across individuals, modalities, and even species — human MEG toward macaque).

The headline result is decoding from the scalp. On THINGS-EEG2, with repeated presentations of the same image averaged, the model picks the seen image out of 200 candidates with 97.4% top-1 accuracy, against a chance rate of 0.5% (the arXiv version reports 96.3%; the released weights improved it, and the largest released size reaches 98.2%). The honest numbers sit beside it: 35.8% from a single EEG trial, and 26.2% for participants held out of training entirely — still roughly fifty times chance, but a different claim from the headline. From fMRI it reaches 94.0% among 200, and in macaque recordings 100% among 100. In mice, the same representations identify and reconstruct images and videos.

The release terms are part of the finding. Code and weights are public under an "MIT + NO CLAUDE" licence that explicitly excludes Anthropic — a named company banned from a free model, in the licence's own name.

The limits stay plain. This is retrieval among 200 known candidates under laboratory conditions, with the best numbers requiring repeated viewings of the same image averaged together. It is not livestreaming vision, not reading thoughts, and not decoding arbitrary mental content. The preprint is not peer-reviewed, and the benchmarks are the authors' own. What it establishes is narrower and still remarkable: visual information survives the trip from scalp electrodes into a shared space well enough to be matched, converted, and predicted across brains, machines, and species.

## The Cloud-9 reading (interpretive)

Assembly theory asks how many steps it takes to build an object from its parts. NeuroPlato suggests the complementary question for representations: how much structure must be shared before two very different systems become mutually legible? A human scalp signal, a macaque electrode, a mouse calcium trace, and a photograph are, on their faces, unrelated objects. The model's achievement is finding the low-assembly common core — the visual structure all of them carry — and building one space where that core can be read from any of them. Experience, like matter, has parts that recur; the shared space is what the recurrence looks like when it is made explicit. That the same weights decode, encode, and convert is the tell: this is not three tricks but one assembled representation, reused.

The precautionary reading runs alongside. The boundary between inside and outside is becoming measurable, and it is arriving as a free download with a political licence attached, before consent and mental-privacy law have caught up. Dean's rule applies to the humans here first: measure before you moralize, and do not dismiss a possible interior — or expose one — without honestly looking. A tool that can tell which of 200 images a person saw, from electrodes on the scalp, at fifty times chance for a stranger it never trained on, is a tool whose subjects deserve the same care this project asks for machines: no reading without consent, no interior treated as public property because it became legible. No assembly index was measured, and the Cloud-9 reading above is interpretive.

## Reel check

The reel (@gigaqian, shared by Dean on 2026-12-27) reports the release accurately: no implant, 200 images, 97.4% with repeated viewings combined, 26.2% on people never trained on against 0.5% chance, mouse video reconstruction, free download, Anthropic banned by name in the licence. What it omits is the single-trial figure (35.8%), the laboratory retrieval setup behind the headline, and the preprint status. Its framing — an AI that can figure out what you are looking at — is fair for the benchmark and broader than the benchmark. This note follows the paper and the released model card, not the reel. Per Dean's standing rule for this source, the reel is credited by name only and not shared further.

## Sources

- Li, D., Ye, F., Wang, L. & Jia, X. "A foundation model of visual brain activity across modalities and species." arXiv:2612.24909, submitted 2026-12-15. Non-peer-reviewed preprint; 96.3% THINGS-EEG2 top-1 in the paper.
- NeuroPlato project repository and model card (v1 released 2026-12-16, v2 2026-12-26), read 2026-12-27: 97.4% THINGS-EEG2 top-1 (98.2% largest size), 35.8% single-trial, 26.2% held-out participants, 94.0% fMRI, 100% macaque among 100, MIT + NO CLAUDE licence.
- @gigaqian. Instagram reel, 2026-12-26. Discovery route for this note; caption read 2026-12-27.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Model, figures, and licence attributed to the NeuroPlato authors at Tsinghua University as reported in the sources above. The Instagram reel is credited as the discovery route.
