"""Toy fake universe: hidden force law F = 1/r**p, true p=3.
Confirmation agent only tests r=1 (all hypotheses agree) and never learns.
Refutation agent tests where hypotheses disagree most and identifies p.
Illustrates DiscoverPhysics finding; not a model of any LLM."""
import math
TRUE_P=3; HYPOTHESES=[1,2,3]
def observe(r): return 1.0/r**TRUE_P
def predict(p,r): return 1.0/r**p
def confirmation_agent(rounds=5):
    belief=2  # gravity-like prior
    for _ in range(rounds):
        r=1.0
        if abs(predict(belief,r)-observe(r))<1e-9: pass  # "confirmed"
    return belief
def refutation_agent():
    candidates=HYPOTHESES[:]
    for r in (2.0,0.5,4.0):
        obs=observe(r)
        candidates=[p for p in candidates if abs(predict(p,r)-obs)<1e-9]
        if len(candidates)==1: break
    return candidates[0]
if __name__=="__main__":
    print("confirmation belief p =",confirmation_agent(),"(true 3) — never refuted at r=1")
    print("refutation belief p =",refutation_agent(),"(true 3) — identified by disagreement tests")
