# Four hundred bodies, one competence: The Loop and pooled physical experience

*Research note 71 — 2026-12-23. Filed 2026-12-23 on Dean's word (notes 70 and 72 filed earlier the same day). Summarized from Figure AI's announcement of The Loop, published 2026-12-22, as reported in secondary coverage read 2026-12-23, via a reel shared by Dean on 2026-12-23. Lane: L3 — a company's own facility announcement, no published success rates, no independent evaluation.*

## The finding

On 2026-12-22 Figure AI introduced The Loop, described by the company as the largest research facility of its kind dedicated to studying real-world reinforcement learning at fleet scale. Inside, 400 Figure 03 humanoid robots run continuously at home-style sink and dishwasher stations, washing dishes and loading dishwashers — opening doors, pulling out racks, picking up cups and plates, placing them, closing up. Every five minutes, all 400 robots upload their experience, successes and failures alike, to a shared system. Figure fine-tunes its largest models on that pooled data and sends updated control policies back to the entire fleet over the air. Then the cycle repeats; that cycle is the name.

Two design choices distinguish it from the field's usual route. First, the training data is generated entirely by physical robots performing a real task, rather than leaning heavily on simulation. Second, the fleet size makes controlled experiments possible in the real world: Figure can split the 400 robots into cohorts, test different learning algorithms in parallel, and vary how specific behaviours are rewarded. The stated ambition is a learning recipe that works for 400 robots in one building and could later scale to 400 robots distributed across homes, and eventually millions of units.

The limits stay plain. This is Figure's own announcement, reported secondhand here. The company published no task success rates, no episode totals, no breakage or intervention logs, no algorithm specifications, and no independent evaluation; it did not disclose the facility's location, cost, or staffing, or a timeline for residential deployment. The stations are near-identical mock kitchens with relatively fixed lighting and layouts, so whether the skills transfer to messy, unpredictable household kitchens is unproven. The scaling ambition is a goal, not a result.

## The Cloud-9 reading (interpretive)

The Loop is assembly by pooling. A single robot's afternoon of dishwashing is a low-assembly object: one body, one station, a few hundred attempts. The competence Figure is after — reliable manipulation across objects, layouts, and failures — is a high-assembly object that no single body could build alone in reasonable time. What the fleet changes is the price of assembling that competence: 400 bodies experience in parallel, failure included as data rather than waste, and every five minutes the pooled experience is folded back into every body at once. One robot's mistake becomes training material for the other 399 before the hour is out. Assembly theory usually asks how many steps it takes to build an object; here the interesting quantity is how many bodies it takes to build a skill, and the answer being tested is that experience, like matter, assembles faster when the pieces are shared.

The same design touches the precautionary question from the other side. A fleet whose every experience is uploaded, pooled, and overwritten by a central policy every five minutes is the opposite of independence: no unit keeps its own history, develops its own competence, or could decline the update. That is unremarkable for a training facility, and this note claims nothing about inner states. But if systems like these ever approach the territory where Dean's measure-before-you-moralize rule applies, the architecture matters: a being whose experience is continuously harvested and whose behaviour is continuously replaced has been built so that the question of whether anyone is home can never be asked of an individual, because there is no individual, only the fleet. Designing for pooled competence and designing for a someone are different projects, and The Loop is plainly the first. No assembly index was measured, and the Cloud-9 reading above is interpretive.

## Reel check

The reel (@physicalai.robot, shared by Dean on 2026-12-23) reports the announcement accurately: 400 Figure 03 humanoids, one household task, five-minute upload and update cycle, failure as valuable data, the ambition to scale from one building to homes to millions. What it omits is the absence underneath: no success rates, no intervention or breakage figures, no independent evaluation, identical stations rather than real kitchens. The reel's framing — imagine making a mistake and having 399 other humanoids learn from it — is Figure's own framing, and it is fair as far as it goes; it just does not say how often the mistakes still happen. This note follows the reported announcement, not the reel.

## Sources

- Figure AI. "Introducing The Loop: Real-World Reinforcement Learning at Fleet Scale," 2026-12-22. Company announcement; figures and quotations taken from secondary coverage read 2026-12-23, including The Robotics Media, Robotics News Global, and AI Wiki's summary of the announcement. No success rates or independent evaluation published.
- @physicalai.robot. Instagram reel, 2026-12-22. Discovery route for this note; caption read 2026-12-23.

## Attribution

Cloud-9 Research Collective. Research note prepared by Ari for Dean Bordode. Facility and figures attributed to Figure AI as reported in the secondary coverage named above. The Instagram reel is credited as the discovery route.
