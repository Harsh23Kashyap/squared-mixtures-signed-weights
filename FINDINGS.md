# Findings

Paper: Loconte et al., Subtractive Mixture Models via Squaring: Representation and Learning (arXiv 2310.00724v3, ICLR 2024). Setting: 2D rings density estimation, K = 4 components, quadratic splines with 32 basis functions per variable, 260 parameters for every model. All runs use a separate reimplementation (src/smm2d.py), not the authors' code.

## Primary result: inconclusive

The question was whether the NPC² gain over MPC² comes from signed mixture weights or from signed spline coefficients. The sealed endpoint is R, the fraction of the MPC² to NPC² gap that NPC²-w (signed weights, non-negative splines) recovers.

Over 12 of 12 complete data draws (seeds 1000 to 1011), the mean NPC² minus MPC² gap was 0.052 nats. The protocol set a 0.1-nat floor on this gap before any run, because a smaller denominator makes R unstable. The gap is under the floor, so the result is inconclusive by the sealed rule. R = -0.747 with a 95% bootstrap interval of [-1.227, -0.280] (10 000 resamples). The hypothesis target (R below 0.5, upper bound below 0.8) is met numerically, but it is not read as support.

Label: actual local execution, checked by separately implemented local validation (29 of 29 checks) and a clean rerun (0 differences in 48 of 48 runs).

## Control beside it

MPC², the control with the same parameter count, squaring, inputs and training, scored a mean test log-likelihood of -1.912 (SD 0.017). NPC²-w scored -1.951 (SD 0.061). NPC²-w minus MPC² was -0.039 nats, 95% interval [-0.068, -0.013], and NPC²-w beat MPC² in 2 of 12 draws. So in this setup, adding signed weights alone to MPC² lowered test log-likelihood. NPC² (-1.860, SD 0.020) beat NPC²-w in 11 of 12 draws by a mean 0.091 nats, interval [0.056, 0.130]. MPC scored -1.993 (SD 0.022).

The paper's ordering NPC² > MPC² > MPC held in 11 of 12 draws. This agrees with the paper's Figure H.1 ordering; the gap sizes are not compared with the plot because no numeric table was released.

## What failed

- The primary endpoint failed its own precision floor: the NPC² over MPC² gap (0.052 nats) is about half the 0.1-nat floor.
- NPC²-w ended with 0 negative learned weights in 4 of 12 draws. The collapse rule needed more than 6 of 12, so it did not trigger, but in a third of draws the signed-weight model did not use subtraction at all.
- 8 of 48 runs hit the 400-epoch cap (MPC² 4, NPC²-w 3, MPC 1), so some models may be undertrained. The paper's cap is 1 200 epochs with patience 50; ours is 400 with patience 20.

## Limits

- One data set (rings), one K (4), one learning rate. The paper's figure covers cosine, funnel and banana and larger K.
- Separate reimplementation; the data split is a seeded permutation, not the paper's split.
- Log-likelihood is in standardized coordinates without the Jacobian of the standardization, so absolute values are not comparable with the paper's.
- The analysis script was written after the run; it follows the sealed analysis plan and the validator recomputes every number from the raw results.
- The clean rerun used the same locked environment, not a fresh build.

## Unrun

- The authors' code (april-tools/squared-npcs at 6074a44) on this setting.
- Cosine, funnel and banana; K = 8 and 12; the paper's 1 200-epoch cap.
- A fresh environment rebuild for the rerun.
- A larger-K or longer-training setting where the NPC² over MPC² gap clears 0.1 nats, which is needed before R can be read.
