# Ideas

## Candidates

1. Where the sign sits: an NPC² variant with signed sum weights but non-negative spline coefficients (NPC²-w), compared with MPC² and full NPC² at equal parameter count on rings. Tests whether mixture-level subtraction alone gives the gain.
2. Data-draw variance: rerun Figure H.1's rings comparison over 12 independent data draws instead of one, to give the NPC² over MPC gap an interval.
3. Initialization range: NPC² initialized uniform in [0, 1] starts all-positive; compare with uniform in [-1, 1] to see whether the gain depends on the starting sign pattern.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Sum of Squares Circuits (Loconte, Mengel, Vergari, AAAI 2025, arXiv 2408.11778), which changes how many squares and which number field, not where the negative values sit. The original paper's MPC² versus NPC² comparison is the nearest existing ablation.

## Chosen hypothesis

Candidate 1. Mechanism: with non-negative inputs, every product component f_i(x1) g_i(x2) is a non-negative bump, and only the squared signed sum can carve out mass, for example the gaps between rings. With signed inputs, each univariate factor can already oscillate, so the square of one component can represent a hole. Hypothesis: on rings at K = 4, NPC²-w recovers less than half of the MPC² to NPC² test log-likelihood gap (recovered fraction R below 0.5). Outcomes that can be told apart: R at least 0.8 (weights carry the gain), R at most 0.2 (inputs carry it), R between (both contribute), and NPC²-w within 0.05 nats of MPC² with no negative learned weight (the variant never used subtraction, which is a mechanism failure, not evidence).
