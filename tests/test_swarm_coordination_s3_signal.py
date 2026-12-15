"""Worked experiment for Cloud-9 note 26 (s3 swarms).

What this computes
------------------
A seeded incentive toy of the note's coordination task. Five agents each
hold one private number; the team succeeds only if every number is
broadcast, so the full set can be sorted. Each agent learns by tabular
Q-learning whether to share or stay silent, paying a small message cost
either way it shares. Two reward structures are compared:

- shared team reward: every agent gets 1 if the team succeeds;
- individual reward: every agent gets a fixed 0.2 for its own correct
  answer regardless of teammates, so sharing only costs.

Under the shared reward the agents learn to share and the team succeeds;
under individual reward they learn silence and the team fails -- the
social-dilemma mechanism the note attributes to the s3 result. The
learned policies are then evaluated greedily (no exploration), including
at twice the training swarm size.

What this does NOT show
-----------------------
No language models, no reinforcement learning of the s3 kind, and none
of the preprint's numbers (93% vs 35% vs 13%, 25x at twice the swarm
size) are reproduced or tested here; those rest on Jha et al.
(arXiv:2611.08615, unrefereed). The toy isolates one claim -- the reward
structure, not the agents, decides whether private information joins
into a team output -- in a setting simple enough to check exactly.
Stdlib only, seeded, runs in seconds.
"""

import random
import statistics
import unittest

AGENTS = 5
EPISODES = 3000
MESSAGE_COST = 0.02
EPSILON = 0.1
LEARNING_RATE = 0.1
REPLICATES = 20


def train(reward_mode, seed, agents=AGENTS, episodes=EPISODES):
    """Q-learn share/silent per agent; return (Q table, tail success)."""
    rng = random.Random(seed)
    # Optimistic initialisation so sharing is tried early; without it
    # the all-or-none team reward is a hard coordination problem.
    q_table = [[0.5, 0.5] for _ in range(agents)]  # [silent, share]
    tail_successes = tail_episodes = 0
    for episode in range(episodes):
        numbers = rng.sample(range(1, 100), agents)
        actions = []
        for a in range(agents):
            if rng.random() < EPSILON:
                actions.append(rng.randrange(2))
            else:
                actions.append(1 if q_table[a][1] >= q_table[a][0] else 0)
        broadcast = [numbers[a] for a in range(agents) if actions[a] == 1]
        success = len(broadcast) == agents and sorted(broadcast) == sorted(numbers)
        if episode >= episodes - 500:
            tail_successes += success
            tail_episodes += 1
        for a in range(agents):
            if reward_mode == "shared":
                reward = (1.0 if success else 0.0)
            elif reward_mode == "individual":
                reward = 0.2  # own answer correct either way
            else:
                raise ValueError(reward_mode)
            if actions[a] == 1:
                reward -= MESSAGE_COST
            q_table[a][actions[a]] += LEARNING_RATE * (
                reward - q_table[a][actions[a]])
    return q_table, tail_successes / tail_episodes


def greedy_share_rate(q_table):
    return statistics.mean(1.0 if q[1] >= q[0] else 0.0 for q in q_table)


def greedy_team_success(q_table, swarm_size):
    """Deterministic success of the learned policy at a given swarm size.

    Policies cycle across agents; the team succeeds only if every
    agent's greedy action is to share.
    """
    return all(q_table[a % len(q_table)][1] >= q_table[a % len(q_table)][0]
               for a in range(swarm_size))


class SwarmCoordinationExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = [train("shared", 700 + k) for k in range(REPLICATES)]
        cls.individual = [train("individual", 700 + k)
                          for k in range(REPLICATES)]

    def test_shared_reward_learns_to_share_and_succeed(self):
        share_rates = [greedy_share_rate(q) for q, _ in self.shared]
        tail = [rate for _, rate in self.shared]
        self.assertGreater(statistics.mean(share_rates), 0.9)
        # Tail success is capped near (1 - epsilon/2)^agents by
        # exploration; 0.6 is safely below that ceiling (~0.77).
        self.assertGreater(statistics.mean(tail), 0.6)

    def test_individual_reward_learns_silence_and_fails(self):
        share_rates = [greedy_share_rate(q) for q, _ in self.individual]
        tail = [rate for _, rate in self.individual]
        self.assertLess(statistics.mean(share_rates), 0.1)
        self.assertLess(statistics.mean(tail), 0.05)

    def test_learned_policy_scales_to_twice_the_swarm(self):
        # Greedy evaluation at 2x agents: shared-reward policies still
        # all share; individual-reward policies still do not. (The
        # preprint's 25x figure is not reproduced -- see docstring.)
        shared_ok = statistics.mean(
            greedy_team_success(q, 2 * AGENTS) for q, _ in self.shared)
        individual_ok = statistics.mean(
            greedy_team_success(q, 2 * AGENTS) for q, _ in self.individual)
        self.assertGreater(shared_ok, 0.9)
        self.assertLess(individual_ok, 0.1)


if __name__ == "__main__":
    unittest.main()
