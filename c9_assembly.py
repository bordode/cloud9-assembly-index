"""C9 assembly index: a small, explicit toy definition for sequences.

Assembly index (here) = minimum number of join steps needed to build a target
sequence from its single-token units, where every intermediate product can be
reused for free. Joins are concatenations. This is a toy sequence version of
the idea from assembly theory, not the molecular assembly index.
"""
import random
from functools import lru_cache


def assembly_index_exact(tokens, max_len=14):
    """Exact index by iterative-deepening search (small inputs only)."""
    t = tuple(tokens)
    if len(t) > max_len:
        raise ValueError(f"exact search limited to {max_len} tokens; use assembly_index_upper")
    if len(t) <= 1:
        return 0
    subs = {t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)}
    units = frozenset((x,) for x in set(t))

    def dfs(pool, steps_left):
        if t in pool:
            return True
        if steps_left == 0:
            return False
        cands = set()
        for a in pool:
            for b in pool:
                c = a + b
                if c in subs and c not in pool:
                    cands.add(c)
        for c in sorted(cands, key=len, reverse=True):
            if len(c) * 2 < 0:
                continue
            if dfs(pool | {c}, steps_left - 1):
                return True
        return False

    for k in range(1, len(t)):
        if dfs(units, k):
            return k
    return len(t) - 1


def assembly_index_upper(tokens):
    """Greedy upper bound: repeatedly merge the most frequent adjacent pair."""
    seq = list(tokens)
    if len(seq) <= 1:
        return 0
    built = set()
    steps = 0
    while len(seq) > 1:
        counts = {}
        for a, b in zip(seq, seq[1:]):
            counts[(a, b)] = counts.get((a, b), 0) + 1
        pair = max(counts, key=lambda p: (counts[p], str(p)))
        new = ("(", pair, ")")
        if new not in built:
            built.add(new)
            steps += 1
        out, i = [], 0
        while i < len(seq):
            if i + 1 < len(seq) and (seq[i], seq[i + 1]) == pair:
                out.append(new)
                i += 2
            else:
                out.append(seq[i])
                i += 1
        seq = out
    return steps


def circuit_tokens(gates):
    """gates: list of (name, qubits) -> list of 'name:q0,q1' tokens."""
    return [f"{n}:{','.join(map(str, q))}" for n, q in gates]


def is_acyclic(rel):
    """rel: n x n 0/1 matrix of 'precedes' relations; True if no directed cycle."""
    n = len(rel)
    indeg = [sum(rel[i][j] for i in range(n)) for j in range(n)]
    stack = [j for j in range(n) if indeg[j] == 0]
    seen = 0
    while stack:
        u = stack.pop()
        seen += 1
        for v in range(n):
            if rel[u][v]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    stack.append(v)
    return seen == n


def transitive_percolation(n, p, seed=None):
    """Random causal set: i<j related with prob p, then transitive closure."""
    rng = random.Random(seed)
    rel = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                rel[i][j] = 1
    for k in range(n):
        for i in range(k):
            if rel[i][k]:
                for j in range(k + 1, n):
                    if rel[k][j]:
                        rel[i][j] = 1
    return rel


def n_relations(rel):
    return sum(map(sum, rel))


def longest_chain(rel):
    n = len(rel)
    best = [1] * n
    for j in range(n):
        for i in range(j):
            if rel[i][j]:
                best[j] = max(best[j], best[i] + 1)
    return max(best) if n else 0
