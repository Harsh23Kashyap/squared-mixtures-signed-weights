# Baseline fidelity

Written 2026-12-05 before any baseline run. The Verdict section is filled after the run.

## Reported

Loconte et al., arXiv 2310.00724v3, Appendix H.1, Figure H.1 (page 30): average test log-likelihood with one standard deviation over 10 runs for MPC, MPC², NPC² with quadratic spline inputs (32 knots) on 2D synthetic data, at equal parameter count. No numeric table is published and no outputs, logs or checkpoints are released, so values are read from the plot and are approximate. On rings, MPC is about -2.0 at the smallest K and NPC² about -1.85 (an NPC² lead of roughly 0.1 to 0.15 nats); MPC² lies between them. Section 5 states the claim as an ordering: squaring helps monotonic PCs, and negative parameters help further.

## Ours

- Separate reimplementation (src/smm2d.py), not the authors' code: the shallow circuit for two variables is c(x) = sum over i of w_i f_i(x1) g_i(x2), with K components, which is what the tree region graph with one split gives. Upstream code is not run in this time box.
- Data generator for rings follows the upstream generator (radii 1, 3, 5, sigma 0.2); the split is a seeded permutation instead of scikit-learn's train_test_split, so the exact samples differ from the paper's.
- Spline domain is the min and max of all three splits plus 1% margin; 32 basis functions per variable.
- Development slice only: rings, K = 4, data seed 42, model seeds 0, 1, 2 (3 runs per model, not 10).
- Training: Adam, learning rate 1e-3, batch 256, initial parameters uniform in [0, 1] (exponentiated for non-negative parameters), early stopping on validation log-likelihood with patience 10 and an epoch cap of 60 (paper: patience 50, cap 1 200). The cap is a time-box cut and can leave models undertrained.
- Log-likelihood is reported in standardized coordinates, without the Jacobian of the standardization; whether the paper adds it is not checked.

## Tolerance

Fixed before running. The baseline passes if, on the development slice, the mean test log-likelihood ordering is NPC² > MPC, and the NPC² minus MPC gap is at least 0.03 nats (a quarter of the smallest plot-read gap) in each of the 3 seeds. MPC² placement is reported but not gated, because the plot does not separate it clearly at small K. Absolute values are not gated: the split, the epoch cap and the Jacobian question make an absolute match uninformative. If the ordering fails, the reproduction is recorded as not matching and the extension design is reconsidered before the seal.

## Verdict

Filled 2026-12-05 after the run (label: actual local execution; receipt results/receipts/baseline-dev.json.gz, outputs results/baseline-dev/results.json).

Mean test log-likelihood over 3 model seeds on rings, K = 4, 260 parameters for every model: MPC -2.290, MPC² -2.165, NPC² -1.877. NPC² minus MPC per seed: 0.455, 0.337, 0.445 nats (3 of 3 at or above 0.03). Ordering NPC² > MPC² > MPC in 3 of 3 seeds.

Within tolerance: the reported ordering is reproduced on the development slice. Absolute values are lower than the plot readings (MPC about 0.3 nats lower), and all 9 runs stopped at the 60-epoch cap, so every model is undertrained here; the gap sizes are larger than the plot's and should not be compared with it. Each run took under 1.2 seconds, so the sealed protocol raises the cap.
