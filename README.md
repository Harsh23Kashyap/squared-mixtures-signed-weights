# Signed weights or signed splines in squared mixtures: a 2D check

[Study website](https://harsh23kashyap.github.io/squared-mixtures-signed-weights/)

This project reimplements one experiment from Loconte et al., Subtractive Mixture Models via Squaring: Representation and Learning (ICLR 2024, arXiv 2310.00724v3), and adds one variant to ask where the gain of squared mixtures with signed parameters comes from.

## Question

On 2D density estimation, NPC² (a squared mixture with signed weights and signed spline coefficients) beats MPC² (the same squared mixture with non-negative parameters). Does the gain come from the signed mixture weights or from the signed spline coefficients? The new variant NPC²-w has signed weights and non-negative splines. The sealed endpoint R is the fraction of the MPC² to NPC² gap that NPC²-w recovers.

## Finding

Inconclusive. Setting: rings, K = 4 components, quadratic splines with 32 basis functions per variable, 260 parameters for every model, 12 of 12 data draws complete (seeds 1000 to 1011).

- The mean NPC² minus MPC² gap was 0.052 nats, under the 0.1-nat floor fixed before any run, so R is not read. R = -0.747, 95% bootstrap interval [-1.227, -0.280].
- Control beside it: MPC² scored a mean test log-likelihood of -1.912; NPC²-w scored -1.951. NPC²-w minus MPC² was -0.039 nats, interval [-0.068, -0.013], positive in 2 of 12 draws.
- NPC² scored -1.860 and MPC -1.993. The paper's ordering NPC² > MPC² > MPC held in 11 of 12 draws.
- NPC²-w learned no negative weights in 4 of 12 draws, and 8 of 48 runs hit the 400-epoch cap.

## What was reproduced, extended and built

- Reproduced (separate reimplementation, not the authors' code): the MPC, MPC² and NPC² ordering on rings at K = 4. The development slice held it in 3 of 3 seeds; see BASELINE_FIDELITY.md.
- Extended and measured: NPC²-w against MPC² and NPC², under the sealed PROTOCOL.md; see FINDINGS.md, CLAIMS.md and claims.json.
- Site: one page in website/ with the question and both results first, a per-draw ledger for all 12 draws and 4 models, a two-model comparison and an export that tools/check_export.py checks against the data.

## How to run

Environment (needs uv; no data downloads, the data are generated in code):

```
cd environment && uv sync --python 3.11 && cd ..
environment/.venv/bin/python -m pytest -q tests
```

Extension run (213.6 s on the laptop it was first run on). The runner checks the seal and refuses to overwrite results/extension, so a new run goes to a fresh folder:

```
environment/.venv/bin/python -B -c "import sys; sys.path.insert(0, 'scripts'); import run_extension; run_extension.main(sys.argv[1])" "$(mktemp -d)/extension"
```

Validator, which recomputes every number from the saved results without importing src/smm2d.py:

```
environment/.venv/bin/python -B validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"
```

Clean rerun and comparison: `python3 scripts/rerun_clean.py`, then `environment/.venv/bin/python -B validate/compare_rerun.py`. Both write fixed output paths and refuse to overwrite them.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Evidence labels

- Extension and baseline: actual local execution.
- Validation: separately implemented local validation (29 of 29 checks, 5 of 5 planted corruptions rejected).
- Rerun: clean rerun in the same locked environment, 0 differences over 48 of 48 runs. Not a fresh build, so not fresh reproduced.
- Site: locally QA checked (39 of 39 checks). Hosting: awaiting deployment.
- Authors' code, other data sets and larger K: unrun.

## Limits

- One data set, one K and one learning rate; the paper's figure also covers cosine, funnel and banana.
- 400-epoch cap with patience 20, against the paper's 1 200 and 50; 8 of 48 runs hit the cap.
- The data split is a seeded permutation, not the paper's split.
- Log-likelihood is in standardized coordinates without the Jacobian of the standardization, so absolute values do not compare with the paper's.
- The analysis script was written after the run; it follows the sealed analysis plan, and the validator recomputes its numbers.

## Licenses and credits

Our code is under the GNU GPL v3 (LICENSE), because the data generators in src/smm2d.py follow GPL-3.0 code from april-tools/squared-npcs at 6074a44. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

This is an independent project. It was written with AI assistance and checked by the author. It is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
