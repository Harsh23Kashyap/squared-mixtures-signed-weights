# Substance

## What an expert learns

On 2D rings at K = 4 with 260 parameters, the NPC² lead over MPC² was only 0.052 nats over 12 draws, too small to split between signed weights and signed splines, while signed weights alone (NPC²-w) scored 0.039 nats below MPC² and lost to NPC² in 11 of 12 draws.

## Strongest objection

The setting is too small to answer the question. At K = 4 with a 400-epoch cap (8 of 48 runs hit it) and one data set, the NPC² over MPC² gap is under the sealed 0.1-nat floor, and NPC²-w had no negative weights in 4 of 12 draws, so its lower score may reflect optimization with signed weights from a uniform [0, 1] start rather than what signed weights can represent. Larger K, the paper's 1 200-epoch cap and the authors' code are unrun.

## Auditor verdict

Accept. All 11 claims in claims.json resolve to their evidence files (results/extension/summary.json, results/extension-validation.json, results/rerun.json, PROTOCOL.md, BASELINE_FIDELITY.md) and every display value appears on the built site. The finding is honest about its size: the primary endpoint is inconclusive under the sealed 0.1-nat floor, and the strongest objection above is stated on the site and in FINDINGS.md. The package is small (one data set, one K, 12 draws) but complete for its sealed question, so it is not parked as thin.
