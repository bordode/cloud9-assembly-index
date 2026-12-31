"""Worked audit bookkeeping for Cloud-9 note 75.

This does not check Lean proofs. It records primary-source counts for the
anonymous constantterm/gln claim and demonstrates, in miniature, why kernel
validity and statement fidelity are separate gates.
"""

COUNTS = {
    "lean_files": 129_496,
    "lean_lines": 18_164_373,
    "challenge_lines": 37_779,
    "challenge_theorems": 3_858,
    "headline_theorems": 29,
    "export_declarations": 2_314_919,
    "con_ron_prefix_declarations": 1_662_498,
    "checks_passed": 6,
    "checks_no_verdict": 2,
    "checks_rejected": 0,
}


def verdict(checks_passed, checks_no_verdict, checks_rejected, semantic_audit_open):
    """Refuse to call a claim proved while any gate remains open."""
    if checks_rejected:
        return "rejected_by_a_checker"
    if semantic_audit_open:
        return "formal_checks_strong_semantics_open" if checks_passed else "semantics_open"
    if checks_no_verdict:
        return "semantics_closed_checker_verdicts_missing"
    return "all_recorded_gates_passed"


def semantic_gap_example():
    """A formal statement can pass while the intended headline fails.

    Formal statement checked: every listed integer is nonnegative.
    Intended headline: every listed integer is positive.
    Zero separates them. This is a logic toy, not evidence about gln.
    """
    values = [0, 1, 2]
    return {
        "formal_statement_passes": all(v >= 0 for v in values),
        "intended_headline_passes": all(v > 0 for v in values),
        "counterexample": 0,
    }


def run():
    c = COUNTS
    return {
        **c,
        "lines_per_file": c["lean_lines"] / c["lean_files"],
        "challenge_share_of_lines": c["challenge_lines"] / c["lean_lines"],
        "con_ron_prefix_coverage": (
            c["con_ron_prefix_declarations"] / c["export_declarations"]
        ),
        "verdict": verdict(
            c["checks_passed"],
            c["checks_no_verdict"],
            c["checks_rejected"],
            semantic_audit_open=True,
        ),
        "semantic_gap": semantic_gap_example(),
    }


if __name__ == "__main__":
    for key, value in run().items():
        print(f"{key}: {value}")
