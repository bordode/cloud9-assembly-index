"""Worked experiment + guards for the quantum-torment Cloud-9 note.

What this computes
------------------
Keeps the still-valid text guards from the original test (DOI,
sections, interpretation correction, limits, index listing when the
index is present) and adds the branch-weight arithmetic the note's
argument actually turns on.  The note states no numerical branch
weights, so the weights below are an explicit TOY chosen only to
respect the note's stated orderings: a last-second swerve is
unlikely, surviving the strike conscious is "far less likely
still", and unconscious survival (coma) is likelier than either.
With those orderings it computes (a) Lewis's conditioning set
(survival, coma included) versus Aranyosi's (consciousness, coma
excluded) and shows the predominant expectation flips; (b) that
the flip is load-bearing on intact > crippled-conscious, by
reversing that ordering; (c) repeated-trial branch weight p**n
decaying while subjective conditional survival stays 1 for any
p > 0, and breaking at p = 0; (d) Aranyosi's own persistent-
vegetative-state hole as a weight threshold.  Note text resolves
repo-layout first (docs/<note> beside tests/), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network: the
original live Crossref DOI check is replaced by a DOI-format
check, since this suite must not touch the network.

What this does NOT show
-----------------------
Anything about whether many-worlds is true, whether quantum
immortality or torment occurs, or what anyone should expect at
death.  The toy weights are illustrative, not measured; the
arithmetic is interpretation-dependent throughout -- it assumes
the no-collapse reading and a subjective-expectation rule the
note itself flags as philosophical, untestable in practice, and
not an established result.  No assembly index is involved.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO WEIGHTS STATED: the note's load-bearing empirical
    claim ("more successfully swerving drivers are observed than
    miraculously surviving pedestrians") carries no numbers, so
    the ordering the conclusion needs cannot be checked from the
    note; the toy below assumes it, it does not verify it.
  * FLAG 2 UNQUANTIFIED CONSENSUS: "most physicists do not take
    quantum immortality as a prediction" is stated with no survey
    or count behind it in the note.
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
NOTE_NAME = "quantum-torment-many-worlds-signal.md"
DOI = "10.1111/j.1467-9329.2012.00540.x"


def _load(rel, fallback_name):
    for p in (_ROOT / rel, _ROOT / "sources" / fallback_name):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    return None


def _condition(weights, keep):
    """Renormalise branch weights over the kept (experienced) set."""
    total = sum(weights[k] for k in keep)
    if total == 0:
        raise ZeroDivisionError("no kept branch carries any weight")
    return {k: weights[k] / total for k in keep}


# Toy branch weights for the highway example.  NOT from the note
# (it states none -- FLAG 1); chosen only to honour its orderings:
# death dominant, coma next, intact swerve unlikely (0.9%),
# conscious crippled survival far less likely still (0.1%).
TOY = {"death": 0.900, "coma": 0.090,
       "crippled_conscious": 0.001, "intact_swerve": 0.009}


class QuantumTormentNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load(f"docs/{NOTE_NAME}", NOTE_NAME)
        assert cls.text is not None, f"note missing: {NOTE_NAME}"

    # --- original text guards (still valid) --------------------------
    def test_note_has_doi(self):
        self.assertIn(DOI, self.text)
        # No-network replacement for the old live Crossref check.
        self.assertRegex(DOI, r"^10\.\d{4,9}/\S+$")
        self.assertIn("2012", DOI)  # registrant suffix year matches

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_carries_interpretation_correction(self):
        self.assertIn("many-worlds is an interpretation",
                      self.text.lower())
        self.assertIn("not an established result", self.text)

    def test_note_states_limits(self):
        self.assertIn("untestable in practice", self.text)
        self.assertIn("the full paper was not read", self.text)
        self.assertRegex(
            self.text,
            re.compile(r"thought experiment, not something to run",
                       re.IGNORECASE))

    def test_note_names_paper_and_date(self):
        for name in ("Aranyosi", "Ratio", "2012", "Lewis",
                     "Struldbrugg"):
            self.assertIn(name, self.text)

    def test_index_lists_note(self):
        raw = _load("docs/research-notes.json", "research-notes.json")
        if raw is None:
            self.skipTest("research-notes.json not staged here; "
                          "checked in a full checkout")
        index = json.loads(raw)
        entries = [e for e in index["notes"]
                   if e["file"] == f"docs/{NOTE_NAME}"]
        self.assertEqual(len(entries), 1,
                         "note must appear once in the index")
        title = self.text.splitlines()[0].lstrip("# ").strip()
        self.assertEqual(entries[0]["title"], title)

    # --- worked experiment: conditioning set is the whole argument ---
    def test_toy_weights_honour_stated_orderings(self):
        self.assertAlmostEqual(sum(TOY.values()), 1.0)
        # "The swerve is the more unlikely event, but surviving the
        # strike is far less likely still."
        self.assertIn("far less likely still", self.text)
        self.assertLess(TOY["intact_swerve"], TOY["coma"])
        self.assertLess(TOY["crippled_conscious"],
                        TOY["intact_swerve"] / 5)  # "far" less

    def test_lewis_vs_aranyosi_conditioning_flips_expectation(self):
        # Lewis: exclude only death (coma counts as survival).
        lewis = _condition(TOY, ["coma", "crippled_conscious",
                                 "intact_swerve"])
        self.assertAlmostEqual(lewis["coma"], 0.90)
        self.assertAlmostEqual(lewis["intact_swerve"], 0.09)
        # Aranyosi: exclude unconscious branches too -- branching
        # "just before the moment of losing consciousness".
        self.assertIn("just before the moment of losing "
                      "consciousness", self.text)
        aranyosi = _condition(TOY, ["crippled_conscious",
                                    "intact_swerve"])
        self.assertAlmostEqual(aranyosi["intact_swerve"], 0.90)
        self.assertAlmostEqual(aranyosi["crippled_conscious"], 0.10)
        # Same weights, opposite predominant expectation: the
        # conditioning set, not the physics, does the work.
        self.assertGreater(lewis["coma"], 0.5)
        self.assertGreater(aranyosi["intact_swerve"], 0.5)

    def test_flip_is_load_bearing_on_intact_beating_crippled(self):
        # Reverse the one ordering Aranyosi needs and torment is
        # back, even under his own conditioning set.
        reversed_toy = dict(TOY, crippled_conscious=0.009,
                            intact_swerve=0.001)
        cond = _condition(reversed_toy,
                          ["crippled_conscious", "intact_swerve"])
        self.assertAlmostEqual(cond["crippled_conscious"], 0.90)
        # Crossover is exactly at equal weights.
        tied = _condition(dict(TOY, crippled_conscious=0.009),
                          ["crippled_conscious", "intact_swerve"])
        self.assertAlmostEqual(tied["intact_swerve"], 0.5)

    def test_repeated_trials_weight_decays_conditional_stays_one(self):
        # Quantum-immortality shape: unconditional surviving-branch
        # weight p**n -> 0, yet conditional on being conscious the
        # subjective survival probability is 1 at every n (p > 0).
        for p in (0.5, 0.9, 0.01):
            weights = [p ** n for n in (1, 5, 10, 20)]
            self.assertEqual(weights, sorted(weights, reverse=True))
            for n in (1, 5, 10, 20):
                cond = _condition(
                    {"survive": p ** n, "die": 1 - p ** n},
                    ["survive"])
                self.assertEqual(cond["survive"], 1.0)
        self.assertAlmostEqual(0.5 ** 20, 9.5367431640625e-07)
        # Edge the note's certainty claim needs: at p = 0 there is
        # no surviving branch to condition on at all.
        with self.assertRaises(ZeroDivisionError):
            _condition({"survive": 0.0, "die": 1.0}, ["survive"])
        self.assertIn("prospect of subjective immortality is "
                      "certain", self.text)

    def test_pvs_hole_is_a_weight_threshold(self):
        # Aranyosi's named hole: conscious PVS re-enters his own
        # conditioning set.  It predominates iff its weight beats
        # the intact branch's.
        self.assertIn("persistent vegetative state", self.text)
        base = {"intact_swerve": 0.009, "crippled_conscious": 0.001}
        small = _condition(dict(base, pvs_conscious=0.002),
                           list(base) + ["pvs_conscious"])
        self.assertLess(small["pvs_conscious"], 0.5)
        self.assertGreater(small["intact_swerve"], 0.5)
        large = _condition(dict(base, pvs_conscious=0.020),
                           list(base) + ["pvs_conscious"])
        self.assertAlmostEqual(large["pvs_conscious"], 2 / 3)
        # Crossover: PVS = intact + crippled weights.
        tied = _condition(dict(base, pvs_conscious=0.010),
                          list(base) + ["pvs_conscious"])
        self.assertAlmostEqual(tied["pvs_conscious"], 0.5)

    def test_bibliographic_arithmetic_from_stated_figures(self):
        m = re.search(r"Ratio\*?,?\s*25\(3\):?\s*249[–-]259",
                      self.text)
        self.assertIsNotNone(m, "volume/pages as stated")
        self.assertEqual(259 - 249 + 1, 11)   # inclusive page count
        self.assertIn("2026-12-09", self.text)  # note date
        self.assertEqual(2026 - 2012, 14)     # paper age at note

    # --- flags --------------------------------------------------------
    def test_flag1_empirical_ordering_claim_has_no_numbers(self):
        sentence = next(s for s in self.text.split(". ")
                        if "more successfully swerving drivers"
                        in s)
        # FLAG: no digit, percentage, or count anywhere in the
        # sentence carrying the load-bearing empirical claim.
        self.assertIsNone(re.search(r"\d|%", sentence), sentence)

    def test_flag2_consensus_claim_unquantified(self):
        self.assertIn("most physicists do not take quantum "
                      "immortality as a prediction", self.text)
        # FLAG: no survey/count figure accompanies it in the note.
        self.assertNotRegex(self.text, r"\d+\s*% of physicists")


if __name__ == "__main__":
    unittest.main()
