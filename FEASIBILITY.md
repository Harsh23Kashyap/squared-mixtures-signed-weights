# Feasibility

Checked 2026-12-05 on an Apple silicon Mac, CPU only.

- Tools: uv 0.11.31, CPython 3.11 (uv-managed), torch 2.2.2, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3.
- Install command used: `cd environment && uv sync --python 3.11` (10.9 s wall, wheels from the shared uv cache). Lockfile: environment/uv.lock; project file environment/pyproject.toml; log environment/uv-sync.log.
- Inputs: no downloads. Data is generated in code from fixed seeds (src/smm2d.py). Reference repository april-tools/squared-npcs at commit 6074a4446fc11311b2ca3bbfd5981afafd841876 (GPL-3.0) was read for the data generator and configuration; its code is not run. Paper PDF sha256 1bc3df3b63f1b029ddac85c56996fb94ba0c2de6d457a09aa3f6f946b77cc1d3.
- Preflight: 6 of 6 tests pass (tests/), including that all four models integrate to 1 on a 400 x 400 grid within 0.01 and have equal parameter counts (260 at K = 4).
- Runtime: the 9 development runs took 0.63 to 1.15 seconds each at a 60-epoch cap (receipt results/receipts/baseline-dev.json.gz). The sealed extension is 12 data draws x 4 models with a 400-epoch cap, so at most about 48 x 8 s, under 7 minutes.
- Disk: the environment is the largest item (torch wheel); results are a few kilobytes.
