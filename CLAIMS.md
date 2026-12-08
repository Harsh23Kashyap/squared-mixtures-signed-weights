# Claims

Every sentence and number meant for the site or the email. Evidence pointers and labels are in claims.json.

- C1: On rings with K = 4 and 260 parameters per model, over 12 of 12 data draws, the result is inconclusive: the mean NPC² minus MPC² gap was 0.052 nats, under the 0.1-nat floor set before the run. (actual local execution)
- C2: R, the fraction of the MPC² to NPC² gap recovered by NPC²-w, was -0.747 with a 95% bootstrap interval of [-1.227, -0.280]. (actual local execution)
- C3: Mean test log-likelihood: MPC -1.993, MPC² -1.912, NPC² -1.860, NPC²-w -1.951. (actual local execution)
- C4: NPC²-w minus MPC² was -0.039 nats, 95% interval [-0.068, -0.013]; NPC²-w beat MPC² in 2 of 12 draws. (actual local execution)
- C5: NPC² beat NPC²-w in 11 of 12 draws by a mean 0.091 nats. (actual local execution)
- C6: The paper's ordering NPC² > MPC² > MPC held in 11 of 12 draws. (actual local execution)
- C7: NPC²-w ended with 0 negative weights in 4 of 12 draws. (actual local execution)
- C8: 8 of 48 runs hit the 400-epoch cap. (actual local execution)
- C9: A separate validator passed 29 of 29 checks and rejected 5 of 5 planted corruptions. (separately implemented local validation)
- C10: A clean rerun of all 48 runs matched with 0 differences. (clean rerun)
- C11: The authors' code was not run; the models are a separate reimplementation. (unrun)
