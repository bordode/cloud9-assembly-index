"""Worked experiment for the Claude Conjectures Cloud-9 note.

Toy funnel arithmetic only. It models nothing about Claude, biology, or
Anthropic's actual selection process. It illustrates one mechanism in
miniature: when generating candidate claims is cheap and testing them is
expensive, the value of the whole exercise depends almost entirely on the
unknown true-positive rate of the catalogued claims -- which is exactly
what paying outside labs to test them, and publishing failures, measures.

Reported figures used (Dec 17, 2026 coverage, see note sources):
  - tens of thousands of candidate discoveries generated
  - 270 conjectures in the open catalog (one source; others say
    "several hundred" -- the discrepancy is flagged in the note)
  - up to $100M in grants; $120,000 cash + $100,000 Claude credits
    per selected project
  - preliminary lab evidence for 4 conjectures; none peer-reviewed
"""

CATALOG_SIZE = 270
PRELIMINARY = 4
CASH_PER_GRANT = 120_000
CREDITS_PER_GRANT = 100_000
GRANT_POOL = 100_000_000


def funnel(candidates: int, catalog: int = CATALOG_SIZE) -> float:
    """Fraction of generated candidates that reach the catalog."""
    return catalog / candidates


def cost_per_confirmed(true_rate: float, catalog: int = CATALOG_SIZE,
                       cash: int = CASH_PER_GRANT) -> float:
    """Cash cost per confirmed discovery if every catalog entry is tested.

    true_rate is the (unknown) fraction of catalogued conjectures that
    turn out to be real and new. This is the number the grant programme
    exists to measure; it cannot be read off the announcement.
    """
    if not 0 < true_rate <= 1:
        raise ValueError("true_rate must be in (0, 1]")
    return catalog * cash / (catalog * true_rate)


def grants_funded(pool: int = GRANT_POOL, cash: int = CASH_PER_GRANT) -> int:
    """How many cash grants the headline pool covers at the stated size."""
    return pool // cash


def scenarios():
    rows = []
    for rate in (0.01, 0.05, 0.10, 0.25, 0.50):
        rows.append({
            "true_rate": rate,
            "expected_confirmed_of_270": CATALOG_SIZE * rate,
            "cash_cost_per_confirmed": cost_per_confirmed(rate),
        })
    return rows


if __name__ == "__main__":
    for n in (10_000, 30_000, 90_000):
        print(f"candidates={n:>6}  catalog fraction={funnel(n):.4%}")
    print(f"preliminary evidence: {PRELIMINARY}/{CATALOG_SIZE} "
          f"= {PRELIMINARY / CATALOG_SIZE:.2%} of catalog")
    print(f"cash grants the $100M pool covers at $120k: {grants_funded()}")
    for row in scenarios():
        print(f"true_rate={row['true_rate']:.0%}  "
              f"expected confirmed={row['expected_confirmed_of_270']:.1f}  "
              f"cash per confirmed=${row['cash_cost_per_confirmed']:,.0f}")
