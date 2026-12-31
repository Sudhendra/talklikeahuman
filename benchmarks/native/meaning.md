# A free meaning judge

[Why](../../reports/review/README.md) · [Script](../../scripts/meaning.py) · [Frozen settings](meaning.json)

The owner approved the plan on December 30, 2026. These rules were written before training.

**The job:** Astra judges meaning well but its plan has a weekly limit. The next training steps need thousands of verdicts. So we teach Inkling to give the verdict Astra would give.

**One change from the plan:** the judge is trained on Inkling, not GLM. One free run can hold both the judge and the writer as saved copies, and all our code already works with Inkling.

- **Teaching material:** 1,335 rewrites by our own model that Astra has already judged. 445 kept the meaning and 890 changed it, from the same drafts where possible. Claude's verdicts are not used.
- **Setting the bar:** 544 rewrites of drafts held out of the teaching. They choose between the copy after one pass and the copy after two, and set how sure the judge must be.
- **Test:** 260 rewrites of drafts from other sources, with Astra's majority verdict of three readings. They are the two 40-draft tests and the public Prose test. Scored once.
- **Pass:** at least 85% of what it accepts is right, and it finds at least 30% of the faithful ones. If it fails, Astra keeps the job and the next step gets smaller.
