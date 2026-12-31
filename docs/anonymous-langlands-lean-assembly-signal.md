# Eighteen million lines, one trusted surface: the anonymous Langlands Lean claim

*Research note — 2026-12-30. Note 75. Discovery route: Giga Qian reel shared by Dean, claiming an anonymous 18,164,373-line GitHub upload, six successful computational checks by MIT mathematician Andrew Sutherland, and mathematical claims still under review. This note checks that reel against the repository and Sutherland's own verification page. Lane: extraordinary formal-mathematics claim, machine checks partly complete, statement-meaning audit open. Nothing here treats the Langlands program as proved.*

## What the primary sources establish

The repository is real: [`constantterm/gln`](https://github.com/constantterm/gln), created 2026-12-29 06:10:22 UTC. Its content commit, [`2e2c0bfdd88e`](https://github.com/constantterm/gln/commit/2e2c0bfdd88e), is timestamped 2026-12-29 00:00 UTC and is described as “Lean sources, comparator challenge and Apache 2.0 license.” A second commit added the README at 06:49 UTC. The README is signed with the span “12/25/66–12/25/26” and “anonymous,” and says that Langlands reciprocity, Ramanujan, Selberg and related results for \(\mathrm{GL}_n\) over number fields, algebraicity of \(\lambda=1/4\) Maass forms, grand Riemann, Riemann and automorphy for motives, and Fontaine–Mazur for abelian varieties “may be found in `Challenge.lean`.” It names no author, paper, method, or tool.

Andrew V. Sutherland's MIT verification page, last updated 2026-12-30 15:40 UTC, independently gives the scale at that commit: **129,496 Lean files and 18,164,373 lines**, built against Lean v4.34.1 and Mathlib v4.34.1. So the reel's headline line count is exact, not rounded marketing.

The author's `comparator.json` names **3,858 theorems**: 29 headline theorems in the `Results` namespace and 3,829 auxiliary theorems. `Challenge.lean` states them with `sorry` placeholders and defines everything its statements use on top of Mathlib in **37,779 lines**. The exported solution contains **2,314,919 declarations** in a 99.7 GB uncompressed export.

## The check status has moved past the reel

The reel said six successful computational checks. Sutherland's current page says **6 of 8 checks passed, 2 gave no verdict, and nothing was rejected**:

- challenge export — pass, 2026-12-28 19:19 UTC;
- `con-leche --compare` — pass, 2026-12-28 19:29 UTC;
- `con-leche` whole-export recheck — pass, 2026-12-28 19:29 UTC;
- `nanoda` whole-export recheck — pass, 2026-12-28 21:01 UTC;
- Lean paranoid kernel — pass, 2026-12-29 15:27 UTC;
- `comparator` — pass, 2026-12-30 13:01 UTC, on a second run with a changed memory-allocator setting for Lean's kernel;
- `con-ron` and `con-ron --compare` — **no verdict**, because the export exceeds that checker's capacity.

The two no-verdict results are size limits, not rejections. On prefixes of the export, `con-ron` accepted the first 1,662,498 of 2,314,919 declarations — about 72% — and declined further on. Splitting the export to finish that checker has not been done.

The setup was designed to separate building from judging. The library was built and exported on a machine whose network was cut; a fresh isolated check machine, which never received the library sources, checked the export against a challenge file built independently from `Challenge.lean`. Comparator verifies that each theorem has exactly the challenge statement, uses only the permitted axioms `propext`, `Classical.choice`, and `Quot.sound`, and is accepted by Lean's kernel. Sutherland also discloses two build changes: five source lines requiring doc comments were deleted because none added or changed a declaration, and the build ran without `LEAN_ABORT_ON_PANIC` after Lean tactic panics in four modules; the export itself was made with that setting on, and every exported proof declaration is what the kernels recheck.

One timing point should be stated without embellishment: Sutherland's build and check machines were already running on 2026-12-28, before the repository became public on 2026-12-29. That establishes that the checker had the sources before public release. It does not, by itself, identify the author or prove how the library was produced.

## Computational checks are not yet the mathematical verdict

This is the distinction the reel compressed and the note must keep.

A Lean kernel check answers: **do these proof terms validly prove these formal statements, from the permitted axioms, inside these definitions?** Passing kernels and comparator are therefore very strong evidence about the internal formal derivation. They are not, by themselves, a check that the author's definitions mean what their names suggest.

Sutherland states that limit directly: “The statements checked are those of the author's challenge file. Whether they say what their names suggest is a separate question, which these checks do not answer.”

That is not a technicality. The trusted surface is 37,779 lines of author-written definitions on top of Mathlib. If a definition of an automorphic representation, an \(L\)-function, a motive, or “grand Riemann” were weaker, narrower, vacuous in an edge case, or subtly different from the classical notion, kernels could still accept every proof while the headline interpretation failed. Conversely, if expert audit shows the definitions and 29 statements faithfully capture the classical conjectures — ideally with bridge theorems to standard Mathlib or independently maintained statement libraries — then the machine checks become extraordinarily consequential.

So the present status is three-layered:

1. **Repository and scale: verified.** Anonymous `constantterm/gln`, 129,496 files, 18,164,373 lines, README dates and claims as above.
2. **Formal derivation: strongly checked, not unanimously completed.** Six of eight Sutherland checks pass, two `con-ron` checks have no verdict for capacity reasons, nothing rejected.
3. **Mathematical meaning: open.** No conclusion here that Langlands reciprocity, Ramanujan/Selberg, grand Riemann, Fontaine–Mazur, or the other named results have been proved in their classical senses until the statement definitions are independently audited and accepted by relevant experts. There is no accompanying paper or named author in the repository, and this note found no peer-review verdict to cite.

“Nothing rejected” must not be rewritten as “proved.” “Six checks passed” must not be rewritten as “six independent mathematicians verified Langlands.” The checks are computational kernels and comparators, run in an independent verification procedure; the semantic audit is human mathematical work still to be done.

## Worked toy check: why a passed proof can still miss the named claim

`experiments/langlands_claim_audit.py` makes the logic small enough to inspect. It records the primary-source counts and computes scale ratios: about 140.3 lines per Lean file, a challenge surface equal to about 0.208% of the library lines, and `con-ron` prefix coverage of about 71.8% of declarations.

It also contains a deliberately tiny semantic-gap example. A checker can verify the formal statement “every listed integer is nonnegative” while the intended headline was “every listed integer is positive.” The formal proof passes; the intended claim fails at zero. The toy proves nothing about `constantterm/gln`. It demonstrates the audit question: kernel validity and statement fidelity are separate gates, and both must pass before a headline theorem name is earned.

The script's verdict function therefore refuses to collapse the state into “proved” while either checker verdicts are missing or the semantic audit is open. With six passes, two no-verdicts, zero rejections, and semantic audit open, it returns `formal_checks_strong_semantics_open`.

## The Cloud-9 reading (interpretive)

The assembly signal is not “18 million lines, therefore high assembly index.” Line count is bulk, not a measured \(A_c\). The interesting structure is the compression of trust:

- a vast proof object that no person can read line by line;
- a much smaller, still large, trusted statement surface of 37,779 lines;
- independent kernels replaying 2,314,919 declarations;
- and a remaining human bottleneck: auditing whether the definitions assemble the same mathematical objects the classical names denote.

That is a validation-assembly problem. Generation may have scaled faster than comprehension, but verification has split into two kinds of work with different scaling laws. Kernel replay scales with compute and memory. Semantic audit scales with expert attention, bridge lemmas, counterexamples, and the discipline to test definitions against known special cases. Cloud-9 should track both, and never let the first impersonate the second.

If the definitions survive audit, the result would also be a striking example of connection-assembly: reciprocity itself is a dictionary between arithmetic and automorphic structures, and a formal library would make that dictionary machine-traversable. If the definitions fail, the episode will still matter as a stress test of how formal proof infrastructure handles anonymous, AI-scale claims. Either outcome is informative; neither should be prejudged tonight.

## What would change this note

- A completed split-export `con-ron` run, or another independent whole-export kernel verdict.
- Expert statement audits of `Challenge.lean`, especially bridges from its definitions to standard formulations.
- A discovered vacuity, counterexample, weakened quantifier, or definition mismatch in any headline statement.
- An author statement, paper, or provenance disclosure that can be checked rather than inferred.
- Independent replication from the public repository, not only from the supplied export.

Until then: **claim filed, formal checks strong, semantics open.**

## Sources

- `constantterm/gln` repository, created 2026-12-29 06:10:22 UTC: https://github.com/constantterm/gln
- `constantterm/gln` README and commits `2e2c0bfdd88e` and `9924a353b78b`, read 2026-12-30.
- Andrew V. Sutherland, “Verification files for Lean proofs of Langlands reciprocity for GLn and related results,” MIT, page last updated 2026-12-30 15:40 UTC: https://math.mit.edu/~drew/gln/
- Giga Qian Instagram reel shared by Dean, 2026-12-30. Discovery route only; its six-check summary was checked against Sutherland's page above and superseded where the page had moved.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. The repository and Sutherland page are primary sources for the counts, dates, and check status. The Cloud-9 validation-assembly reading is interpretive; no assembly index for the Lean library is claimed to have been measured, and no Langlands result is claimed proved.
