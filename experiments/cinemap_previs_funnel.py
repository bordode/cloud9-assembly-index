"""Toy arithmetic: previs sketch -> generated shot.

Separates what is cheap (blocking a shot in a rough 3D sketch) from what
remains expensive/unmeasured (whether the generated final keeps the camera
move, framing, and continuity). Numbers are illustrative, not TapNow data.
"""

def shots_per_day(sketch_minutes, generate_minutes, review_minutes, day_minutes=480):
    cycle = sketch_minutes + generate_minutes + review_minutes
    return day_minutes / cycle

def usable_shots(attempts, keep_rate):
    """Expected usable shots if each generation independently passes review."""
    return attempts * keep_rate

def attempts_for_usable(target, keep_rate):
    return target / keep_rate

def cost_per_usable(attempt_cost, keep_rate):
    return attempt_cost / keep_rate

if __name__ == "__main__":
    # Illustrative: 3 min sketch (sponsored demo claim), 5 min generate, 2 min review
    print("shots/day at 3+5+2 min cycle:", shots_per_day(3, 5, 2))
    for rate in (0.1, 0.25, 0.5, 0.9):
        print(f"keep_rate={rate}: attempts for 10 usable = {attempts_for_usable(10, rate):.1f}, "
              f"cost/usable at $1/attempt = ${cost_per_usable(1, rate):.2f}")
