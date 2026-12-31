"""Toy checks for Cloud-9 note 74.

This is deliberately not a causal-set quantum-gravity model and not an
assembly-theory measurement. It demonstrates two bookkeeping points:
1. transitive percolation produces an acyclic partial order;
2. if a growth rule is explicitly penalized by a complexity proxy, finding
   a lower proxy afterward is circular rather than evidence for suppression.
"""
import math
import random
import statistics


def transitive_percolation(n=24, p=0.18, seed=74):
    """Return transitive closure of a random DAG with edges i<j."""
    rng = random.Random(seed)
    rel = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                rel[i][j] = True
    for k in range(n):
        for i in range(n):
            if rel[i][k]:
                row_i, row_k = rel[i], rel[k]
                for j in range(n):
                    row_i[j] = row_i[j] or row_k[j]
    return rel


def relation_count(rel):
    return sum(sum(row) for row in rel)


def height(rel):
    n = len(rel)
    longest = [1] * n
    for j in range(n):
        preds = [longest[i] for i in range(n) if rel[i][j]]
        if preds:
            longest[j] = max(preds) + 1
    return max(longest, default=0)


def is_acyclic(rel):
    return all(not rel[i][i] for i in range(len(rel)))


def penalized_sample(values, beta=0.08, seed=74):
    """Resample with weights exp(-beta*value): lower mean is built in."""
    rng = random.Random(seed)
    weights = [math.exp(-beta * v) for v in values]
    return rng.choices(values, weights=weights, k=len(values))


def run(trials=300):
    counts, heights = [], []
    for seed in range(trials):
        rel = transitive_percolation(seed=seed)
        assert is_acyclic(rel)
        counts.append(relation_count(rel))
        heights.append(height(rel))
    penalized = penalized_sample(counts)
    return {
        "trials": trials,
        "mean_relations": statistics.mean(counts),
        "mean_height": statistics.mean(heights),
        "penalized_mean_relations": statistics.mean(penalized),
        "postselection_success_probability": 0.25,
        "postselection_discarded_fraction": 0.75,
    }


if __name__ == "__main__":
    for key, value in run().items():
        print(f"{key}: {value}")
