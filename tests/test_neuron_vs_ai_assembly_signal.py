"""Worked toy for the neuron-vs-AI Cloud-9 note 76 (2026-12-31).

A leaky integrate-and-fire (LIF) unit remembers time: the same total input,
clustered, crosses threshold and spikes; spread out, it leaks away.
A stateless sigmoid unit has no memory: permuting the input order permutes
its outputs but changes nothing else.

Textbook values from the reel: rest -70 mV, threshold -55 mV.
This is an illustration, not a model of a real neuron.
"""

import math
import unittest

REST_MV = -70.0
THRESHOLD_MV = -55.0
LEAK = 0.6  # fraction of the climb above rest kept each step


def lif_spike_count(inputs, refractory_steps=1):
    """Count spikes for a sequence of input currents (mV steps).

    Each step: add input, fire and reset to rest if at/above threshold
    (then ignore input for `refractory_steps` steps), otherwise leak
    toward rest.
    """
    voltage = REST_MV
    spikes = 0
    refractory = 0
    for current in inputs:
        if refractory > 0:
            refractory -= 1
            voltage = REST_MV
            continue
        voltage += current
        if voltage >= THRESHOLD_MV:
            spikes += 1
            voltage = REST_MV
            refractory = refractory_steps
        else:
            voltage = REST_MV + (voltage - REST_MV) * LEAK
    return spikes


def sigmoid_unit(inputs, weight=1.0, bias=0.0):
    """Stateless artificial unit: one output per input, no memory."""
    return [1.0 / (1.0 + math.exp(-(weight * x + bias))) for x in inputs]


class TestNeuronVsAiAssemblySignal(unittest.TestCase):
    def test_clustered_input_fires_spread_input_does_not(self):
        # Same total input (30), different timing.
        clustered = [10.0, 10.0, 10.0]
        spread = [10.0, 0.0, 0.0, 10.0, 0.0, 0.0, 10.0]
        self.assertEqual(sum(clustered), sum(spread))
        self.assertGreaterEqual(lif_spike_count(clustered), 1)
        self.assertEqual(lif_spike_count(spread), 0)

    def test_sigmoid_outputs_ignore_order(self):
        inputs = [10.0, 0.0, 0.0, 10.0, 0.0, 0.0, 10.0]
        permuted = [10.0, 10.0, 10.0, 0.0, 0.0, 0.0, 0.0]
        # Same multiset of outputs: timing changes nothing for this unit.
        self.assertEqual(
            sorted(sigmoid_unit(inputs)), sorted(sigmoid_unit(permuted))
        )

    def test_sigmoid_output_is_bounded_and_stateless(self):
        outputs = sigmoid_unit([10.0, 10.0, 10.0])
        self.assertTrue(all(0.0 < y < 1.0 for y in outputs))
        # Identical inputs give identical outputs: no memory of the last.
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[1], outputs[2])

    def test_reset_and_refractory_limit_firing(self):
        # A huge sustained input cannot fire every step: after a spike the
        # voltage resets to rest and the refractory step ignores input.
        sustained = [100.0] * 6
        spikes = lif_spike_count(sustained, refractory_steps=1)
        self.assertLess(spikes, len(sustained))
        self.assertGreaterEqual(spikes, 1)

    def test_no_input_no_spike(self):
        self.assertEqual(lif_spike_count([0.0] * 20), 0)
        self.assertEqual(lif_spike_count([]), 0)


if __name__ == "__main__":
    unittest.main()
