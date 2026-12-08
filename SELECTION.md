# Paper selection

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was recorded but not gated in full.

## Candidate 1: Subtractive Mixture Models via Squaring: Representation and Learning

- Venue and year: ICLR 2024 (spotlight per the repository README); arXiv 2310.00724v3, 26 Apr 2024
- Authors (arXiv API and PDF page 1): Lorenzo Loconte (Edinburgh), Aleksanteri M. Sladek (Aalto), Stefan Mengel (Artois, CRIL), Martin Trapp (Aalto), Arno Solin (Aalto), Nicolas Gillis (Mons), Antonio Vergari (Edinburgh). Vergari is last author, 7 of 7, School of Informatics affiliation.
- Open access: https://arxiv.org/abs/2310.00724 and https://openreview.net/forum?id=xIHi5nxu9P
- Code: https://github.com/april-tools/squared-npcs at commit 6074a4446fc11311b2ca3bbfd5981afafd841876. LICENSE file read: GNU GPL v3. The README marks this implementation as deprecated in favour of the sos-npcs repository; it remains public and runnable.
- Data: the 2D synthetic sets (rings, cosine, funnel, banana) are generated in code (src/datasets/wrappers/artificial.py, numpy RandomState), so no download and no data license question. The UCI sets (Power, Gas, Hepmass, MiniBooNE, BSDS300) come from zenodo record 1161203; not needed for the chosen experiment.

### Feasibility gate
- Authorship: pass (verified above).
- Access: pass (arXiv PDF, 35 pages).
- Artifact: pass (pip requirements.txt, pure Python on PyTorch; no compile step). Pins torch~=2.2.0, numpy<2.0.0, pandas<2.0.0; macOS arm64 CPU wheels exist for torch 2.2.
- Data: pass (generated in code).
- Compute fit: pass, estimated. The 2D experiment uses 10 000/1 000/2 000 train/validation/test samples, batch size 256 (about 40 steps per epoch), a circuit over 2 variables with 4 to 12 components. The paper's grid (econfigs/artificial-data-continuous.json) is 4 data sets x 3 values of K x 3 model types = 36 runs of up to 1 200 epochs with early stopping at patience 50. The reduced plan is 1 or 2 data sets, one K, the 3 model types (MPC, MPC², NPC²), with an epoch cap; estimated under 15 minutes per run of the plan, so under 30 minutes with the clean rerun. Not yet timed: unrun.
- Scale where the effect still shows: Fig. H.1 shows the NPC² advantage over MPC already at K = 4 on rings and cosine; at small K the effect is largest, so a small grid keeps it.
- Wall-clock timing study: no. Local LLM generation: no (the GPT2 distillation experiment is excluded).
- Result: PASS.

### Substance scores
- Scientific value (30): 24. A clear, falsifiable claim (negative parameters, not squaring alone, raise expressiveness at equal parameter count) with a built-in control (squared monotonic PC).
- Centrality (25): 23. Squared non-monotonic circuits are the core line of his recent work (this paper, then Sum of Squares Circuits).
- Headroom (20): 13. The 2D result is a figure with 10 runs; seed spread, parameter-count parity and the discrete Binomial case leave room to test.
- Scale invariance (15): 13. The effect is shown at the smallest model sizes.
- Application and fit (10): 7. Density estimation on 2D data is a toy setting; fits a CPU laptop well.
- Total: 80 of 100.

## Candidate 2: Sum of Squares Circuits

- Venue and year: AAAI 2025; arXiv 2408.11778v3, 24 May 2025
- Authors (arXiv API): Lorenzo Loconte, Stefan Mengel, Antonio Vergari (last author, 3 of 3). Affiliations not checked.
- Code: https://github.com/april-tools/sos-npcs (named in the candidate 1 README). License not read.
- Gate: not run, because candidate 1 passed first (speed-first rule).

## Chosen paper

Chosen paper: Subtractive Mixture Models via Squaring: Representation and Learning (Loconte et al., ICLR 2024, arXiv 2310.00724v3). It passed the gate first, it is central to the professor's research line, its primary 2D experiment needs no data download, and it has a built-in control (squared monotonic PC) that separates the effect of negative parameters from the effect of squaring.
