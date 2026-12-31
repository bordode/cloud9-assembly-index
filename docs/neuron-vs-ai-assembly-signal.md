# Same word, different creature: the neuron that remembers time and the unit that does not

*Research note 76 — 2026-12-31. Summarized from an Instagram reel by Dr Rahul Saha, "BIOLOGICAL NEURON vs AI NEURON: PART 2" (13 seconds), shared by Dean on 2026-12-31. Lane: L3 — a social-media explainer, secondary source; the caption's textbook values are reported as given, not independently verified here. Prepared with Ari.*

## The finding

Both neurons start by adding up their inputs. What happens next is completely different.

The biological neuron, as the reel presents it, is a leaky accumulator in time. Input current pushes the membrane voltage up while charge keeps leaking away. At −55 mV the neuron fires: a spike travels down the myelinated axon to the terminals, the voltage resets to −70 mV, and the climb begins again. The output is not a number but an event — a spike, at a moment, after a history of climbing and leaking.

The artificial neuron is a stateless weighted sum. Each input is multiplied by a weight (gold for positive, blue for negative in the reel's animation), everything is added together with a bias, and a sigmoid turns the total into a number between 0 and 1. Same inputs, same output, every time. As the caption puts it, the big difference is time: the living neuron builds up charge and speaks in spikes; this artificial one gives a single number for each set of inputs, with no memory of the last.

## The Cloud-9 reading (interpretive)

The shared word "neuron" hides two different assembly strategies. In the artificial unit, all the structure lives in the weights: a fixed recipe, assembled during training, then applied identically forever. The unit itself assembles nothing over time; order and timing of inputs are invisible to it, because there is no "over time" inside it. In the biological neuron, part of the structure lives in the dynamics: leak, threshold, reset. The same total input, clustered, crosses threshold and fires; spread out, it leaks away and never does. Timing is not decoration on the signal — timing is part of what the signal is assembled from. Memory, in the living case, sits partly in the trajectory of the voltage itself, not only in stored parameters.

That contrast is the assembly signal here. A system of stateless units assembles its competence in advance, in weights, and then computes. A system of spiking, leaky units also assembles competence in the moment, in when things happen relative to each other — temporal assembly. Neither is declared better here; they are different answers to where structure is kept. But any claim that an artificial network "works like the brain" because both contain "neurons" has to say which of these it means, and measure the difference before claiming the sameness. This note claims nothing about consciousness in either system. No assembly index was measured, and the reading above is interpretive.

A worked toy accompanies this note (`tests/test_neuron_vs_ai_assembly_signal.py`): a leaky integrate-and-fire unit with rest −70 mV and threshold −55 mV fires on clustered input and stays silent on the same total input spread out, while a sigmoid unit returns the identical multiset of outputs regardless of input order. The toy illustrates the timing point; it is not a model of a real neuron.

## Cautions

The reel simplifies, in both directions. Real artificial networks are not always stateless: recurrent networks carry state step to step, and transformers carry context through attention and position, so memory can be supplied by architecture around stateless units. The caption's claim holds for the single feedforward unit it shows, not for every artificial system built from such units. In the other direction, biological neurons are far richer than a leaky integrate-and-fire sketch: dendritic computation, many ion channel types, adaptation, neuromodulation, and plasticity all shape real firing, and none appears in thirteen seconds. The −55 mV threshold and −70 mV rest are textbook values; real values vary by cell type and state. The reel is a teaching contrast, not a measurement, and this note treats it that way.

## Sources

- Saha, Rahul (Dr Rahul Saha, @rahulsaha_neurobiologist). "BIOLOGICAL NEURON vs AI NEURON: PART 2." Instagram reel, 2026-12-30. https://www.instagram.com/reel/Dhk-LyENVvX/ — caption read 2026-12-31; values and framing as given there, shared by Dean on 2026-12-31.

## Attribution

Cloud-9 Research Collective. Research note prepared with Ari for Dean Bordode. The reel is Dr Rahul Saha's; the link was shared by Dean on 2026-12-31.
