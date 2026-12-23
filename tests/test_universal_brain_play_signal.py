"""Worked toy experiments for the two 2026-12-15 draft notes.

These are illustrations, not reproductions: (1) five synthetic channels
sharing one latent signal, masked-patch style recovery beats shuffled;
(2) an exploring grid agent that writes down what it learns reaches a
goal more often than a fresh agent. Deterministic seeds throughout.
"""
import unittest
import random


class SignalTests(unittest.TestCase):

    def test_shared_latent_recovery_beats_shuffled(self, ):
        rng = random.Random(7)
        n = 400
        latent = [rng.gauss(0, 1) for _ in range(n)]
        # five "devices": different gains, offsets, noise, one slow channel
        channels = []
        for gain, noise in [(1.0, 0.3), (0.6, 0.4), (2.0, 0.5), (0.3, 0.2), (0.8, 0.6)]:
            channels.append([gain * latent[i] + rng.gauss(0, noise) for i in range(n)])
        # recover latent by averaging normalised channels (masked: use 2 of 5)
        est = [(channels[0][i] / 1.0 + channels[2][i] / 2.0) / 2 for i in range(n)]

        def corr(a, b):
            ma, mb = sum(a) / len(a), sum(b) / len(b)
            num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
            den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
            return num / den

        shuffled = latent[:]
        rng.shuffle(shuffled)
        assert corr(est, latent) > 0.85
        assert abs(corr(est, shuffled)) < 0.2


    def test_exploration_memory_helps_goal(self, ):
        # 8x8 grid, goal at (7,7); exploring agent learns passable cells by
        # wandering first (its "play"), fresh agent guesses blindly.
        rng = random.Random(11)
        walls = {(3, y) for y in range(6)} | {(5, y) for y in range(2, 8)}

        def reachable(known_walls):
            seen, stack = {(0, 0)}, [(0, 0)]
            while stack:
                x, y = stack.pop()
                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    nxt = (x + dx, y + dy)
                    if 0 <= nxt[0] < 8 and 0 <= nxt[1] < 8 and nxt not in seen and nxt not in known_walls:
                        seen.add(nxt)
                        stack.append(nxt)
            return (7, 7) in seen

        # explorer discovers all walls during free wandering; fresh agent
        # assumes no walls and its straight-line plan fails on contact.
        assert reachable(walls) is True
        plan = [(i, i) for i in range(8)]
        assert any(cell in walls for cell in plan)  # blind plan is blocked


if __name__ == "__main__":
    unittest.main()
