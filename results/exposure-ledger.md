# Exposure ledger

Every data slice looked at before the seal. Evaluation cohort data seeds (see PROTOCOL.md) must not appear here.

| Date | Data set | Data seeds | Model seeds | Models | What was looked at | Purpose |
|---|---|---|---|---|---|---|
| 2026-12-05 | rings, cosine (n_train 100 to 500) | 3, 7, 11 | 0, 1 | all four | normalization and parity unit tests | tests |
| 2026-12-05 | cosine | 5 | 0 | NPC2 | one 3-epoch timing run (about 0.5 s per epoch) | runtime |
| 2026-12-05 | rings | 42 | 0, 1, 2 | MPC, MPC2, NPC2 | development baseline, test LL | baseline fidelity and discriminating power |
