# A warp bubble in fifteen qubits: analogue transport and a trapped signal

*Research note — 2026-12-14. Summarized from Jim Lawrence / Lawrence AI Solutions, LAS-Q1 Studio warp-drive analogue experiment, reel shared by Dean on 2026-12-14 and the creator's project page read the same day. Lane: L2 — independent, creator-reported simulation; no peer-reviewed paper found. The underlying Alcubierre geometry is established theory; the qubit circuit is an analogue model of transport, not a test of spacetime.*

## The finding

Miguel Alcubierre's 1994 warp metric describes a bubble of flat space carried faster than light by contracting space ahead of it and expanding space behind it. The ship inside never moves faster than light locally. The geometry carries a known catch: once the bubble's effective speed exceeds light speed, horizon-like structures form — a region behind the ship from which no signal can reach it, and a region in front into which the ship cannot send a signal. Light from the cabin cannot reach the front wall. The metric also demands exotic matter violating the energy conditions, and quantum-vacuum effects are expected to prevent a real bubble from ever exceeding light speed. It is a solution of Einstein's equations, not a machine.

Lawrence's experiment models one piece of that picture — transport across the bubble — as a quantum circuit. Fifteen qubits on an IBM quantum computer stand in a line, each qubit a point in space, the ship in the middle, link strengths standing in for how fast light moves between points. One particle of light is fired from the ship qubit, and after ten steps the measurement asks how much of it has escaped the bubble region. Three configurations are reported: no warp, 74% escaped; a slower-than-light bubble, 42% escaped; a faster-than-light bubble, 5.9% escaped — trapped, in the reel's word. A second IBM machine (ibm_marrakesh) is reported to agree in kind: 11% escaped in the faster-than-light configuration against 43% slower-than-light. The headline run carries a job ID (dc2e6dqnj2vs73dgjpc0, ibm_kingston) that anyone with IBM Quantum access can look up.

The prediction record needs its qualification kept on the face of the note. The reel says the simulator predicted 6.3% before the run and the hardware measured 5.9%. The creator's own project page adds what the reel leaves out: the original model predicted 17.7% for this configuration — a miss — and the 6.3% figure comes from a v3 companion prediction. The page also publishes a broader accuracy record: 49 model-versus-hardware comparisons, mean absolute difference 2.55 percentage points, 37 of 49 within 3 points, 48 predictions saved before results with 29 formally registered, and one post-run correction preserved alongside the original records. The page states the limit plainly: "A circuit analogue, not a physical warp engine. This experiment does not demonstrate propulsion or faster-than-light travel."

## The Cloud-9 reading (interpretive)

For Cloud-9, the signal is analogue modelling done with its records kept straight. A fifteen-qubit line cannot bend spacetime, but it can stand in for a geometry no one can build, and the stand-in can be checked: predict first, register the prediction, run the hardware, publish the miss alongside the hit. The 17.7% miss matters as much as the 5.9% measurement — a record that keeps its failures is a record that can be trusted about its successes, and the quality of that record is what any later assembly from it depends on.

The trapping result itself is the geometry's, not the circuit's discovery: horizons in a superluminal bubble are established theory, and the circuit reproduces the shape of that result in miniature — escape collapses when the analogue wall outruns the signal. The limits stay plain. This is creator-reported work with no peer-reviewed paper; the percentages are the creator's reported measurements, not independently verified for this note; the job ID is checkable only with IBM Quantum access. Nothing here shows a warp drive is buildable, and the creator does not claim it does. No assembly index was measured, and the Cloud-9 reading above is interpretive.

## Reel check

The Instagram reel (@lawrence_ai_solutions, shared by Dean on 2026-12-14) presents the experiment fairly in its fine print — "a model of the physics, not a real warp drive," job ID given, percentages as measured — with one softening: "my simulator predicted 6.3% before the run" omits the original model's 17.7% miss and that 6.3% is the v3 companion prediction, both stated on the creator's project page. This note follows the project page. The horizon picture in the reel matches the established Alcubierre literature.

## Sources

- Lawrence AI Solutions. "LAS Quantum | LAS-Q1, Research & Learning." https://lawrenceaisolutions.com/quantum/ — warp-drive analogue experiment page, prediction record including the 17.7% original-model miss and the 6.3% v3 companion prediction, 49-comparison accuracy record; read 2026-12-14.
- @lawrence_ai_solutions. "Light went in. Only 5.9% got out." Instagram reel, 2026-11-29. https://www.instagram.com/reel/DgV6KHYp_D2/ — the discovery route for this note; caption and stored description read 2026-12-14.
- Alcubierre, M. "The warp drive: hyper-fast travel within general relativity," *Classical and Quantum Gravity* 11, L73–L77, 1994 — the metric; exotic matter requirement stated by the author.
- Clark, C. & Larson, S. L. "Null geodesics in the Alcubierre warp drive spacetime: the view from the bridge," arXiv:gr-qc/9907019 — horizon-like causal structures fore and aft of a superluminal bubble; excerpt read 2026-12-14, full paper not read.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Experiment and figures attributed to Jim Lawrence / Lawrence AI Solutions as creator-reported; geometry attributed to Alcubierre (1994) and Clark & Larson. The Instagram reel is credited as the discovery route.
