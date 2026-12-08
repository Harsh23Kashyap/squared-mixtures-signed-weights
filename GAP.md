# Gap

## Demonstrated

Loconte et al. (arXiv 2310.00724v3, ICLR 2024) show that squaring a circuit with real, unconstrained parameters (NPC²) gives a tractable density that can subtract probability mass. On 2D synthetic data (rings, cosine, funnel, banana; 10 000/1 000/2 000 samples, Appendix H.1, Figure H.1) NPC² reaches a higher average test log-likelihood than a monotonic PC (MPC) and a squared monotonic PC (MPC²) at the same parameter count, over 10 runs, with quadratic spline inputs. Theorem 1 gives an exponential separation from structured-decomposable monotonic PCs. The 2D evidence is a plot without a table and uses one data draw.

## Reproducible here

The 2D rings experiment at K = 4 runs on a laptop CPU in under 2 seconds per model with a separate reimplementation (src/smm2d.py). On a development slice (1 data draw, 3 model seeds) the ordering NPC² > MPC² > MPC held in 3 of 3 seeds (BASELINE_FIDELITY.md). The UCI and GPT2 distillation results are not reproduced.

## Weakness

NPC² allows negative values in two places at once: the sum-layer weights and the input spline coefficients. In the shallow two-variable circuit a negative weight can be absorbed into the sign of an input, so "negative parameters help" does not say which place carries the gain. The paper's subtraction story (Section 2, mixtures that subtract components) points to the weights; the spline inputs can already go negative on their own. The paper does not separate the two, and Figure H.1 varies data sets and K but uses one data draw per set.

## Prior work

The paper itself contrasts MPC² with NPC² (squaring without versus with negative parameters) but not negative weights with non-negative inputs. Its Section 5 notes no gain with categorical inputs, which are already flexible, which is close in spirit. Sum of Squares Circuits (Loconte, Mengel, Vergari, arXiv 2408.11778) studies sums of several squares and complex parameters, not where the sign sits. No literature search was run (quick depth), so a prior ablation may exist.

## Outcomes

Useful: a clear split. If the weight-only variant recovers at least 80% of the MPC² to NPC² gap, subtraction between components is enough; if it recovers at most 20%, the gain comes from signed inputs. Tie: the variant's mean is within 0.05 nats of MPC² (or of NPC²). Failure: the cohort leaves the 95% interval of the recovered fraction spanning both 0.2 and 0.8, or training fails to stop before the epoch cap on most runs, so the comparison is about optimization length.
