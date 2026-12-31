# A free meaning judge

[Why](../../reports/review/README.md) · [Script](../../scripts/meaning.py) · [Frozen settings](meaning.json)

**Status, December 30, 2026: failed. Astra keeps the job.** On the held-out drafts, no bar with at least 10 accepted rewrites was right 85% of the time. With no bar to use, it accepts nothing on the test and cannot pass.

| Copy | Held-out drafts (AUC) | Test (AUC) |
|---|---:|---:|
| Before training | 0.702 | 0.716 |
| After one pass | 0.847 | |
| After two passes, chosen | 0.857 | 0.803 |

AUC is how often it scores a faithful rewrite above an unfaithful one. It learned to rank, but its surest answers are still wrong too often to be trusted alone. Round 1 skips it, as [its rules](round1.md) say. Reinforcement learning needed this judge to pass, so step 4 of the plan does not qualify as it stands.

The owner approved the plan on December 30, 2026. These rules were written before training.

**The job:** Astra judges meaning well but its plan has a weekly limit. The next training steps need thousands of verdicts. So we teach Inkling to give the verdict Astra would give.

**One change from the plan:** the judge is trained on Inkling, not GLM. One free run can hold both the judge and the writer as saved copies, and all our code already works with Inkling.

- **Teaching material:** 1,335 rewrites by our own model that Astra has already judged. 445 kept the meaning and 890 changed it, from the same drafts where possible. Claude's verdicts are not used.
- **Setting the bar:** 544 rewrites of drafts held out of the teaching. They choose between the copy after one pass and the copy after two, and set how sure the judge must be.
- **Test:** 260 rewrites of drafts from other sources, with Astra's majority verdict of three readings. They are the two 40-draft tests and the public Prose test. Scored once.
- **Pass:** at least 85% of what it accepts is right, and it finds at least 30% of the faithful ones. If it fails, Astra keeps the job and the next step gets smaller.
