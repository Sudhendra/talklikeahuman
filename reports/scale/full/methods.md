# Full review and factual counterfactuals

## Scope

The original [100-pair audit](../README.md) remains frozen. The extension uses the other 400 pairs, in shuffled ten-source packets with the same rubric, models and prompt templates. Every draft gets a grade from each of the two services, including the one that generated it. Disagreements are retained. Neither service sees the other’s vote. The 100 reserved answers are excluded from all model calls. See the [source description and limitations](../methods.md).

The JSON field `initial_audit` marks the first 100 sources in the full local corpus. In the [summary](summary.json), the two entries under `by_wave` refer to that initial sample (True) and the extension (False). The [CSV](screen.csv) contains per-draft scores without article text, names or reviewer comments. The local review page in `data/scale/full/` contains the text and reasons. The original sample is part of the 500 and should only be counted once.

## From a draft to a preference example

1. Both draft versions must pass both masked reviews and the original length, edit and anchor criteria. The two versions must also differ after token normalization.
2. To overlap model workloads, the first reviewer proposed edits for families where it passed both drafts. Proposals use fresh requests. Some were subsequently excluded by the other reviewer or automatic filters. Each proposed edit selects one factual span shared by the reference and both drafts. A model can abstain.
3. Check that the span occurs once as a whole term in all three passages, the replacement is absent and reversing the edit restores each original byte for byte. Generate three changed versions with a literal substitution. The edited reference is synthetic.
4. Each service separately receives the original trio and the proposed change, with instructions to check both versions for plausibility, semantic consistency and unintended consequences. The services see the substitution explicitly. These checks are separate from the masked draft reviews. Any objection quarantines the source from training previews. The checks may miss errors. Spot checks of local context supplied [additional exclusions](../../../scripts/build_training.py). No failed votes were upgraded.
5. Exclude unresolved account, author and license records and any reported creation or last edit on or after November 30, 2022 from training previews. This is a conservative proxy for provenance. It does not prove human authorship or clear training rights. The license version of the actual revision and the services’ output terms still require review.
6. Keep the accepted edited families together. Place other eligible and unflagged families in a separate supervised pool. Sample approximately 60% supervised and 40% preference families across topic and length strata with seed 732. Keep surplus examples in reserve. Prefer the wordy draft when both drafts qualify for supervised learning. Check exact and near overlap across families, including the synthetic versions and earlier reserved suites.
7. In groups of four families, randomize which fact starts each comparison and which generator supplies the first input. The two choices are crossed to reduce shortcuts. The control and reversal arms use exactly the same pair of candidate answers. The first row is identical in both arms. On the second row, only the reversal arm changes one fact in the prompt and exchanges the two labels. This experiment changes the prompt and preference together. It does not isolate the causal effect of switching labels alone.

## Files

The [export manifest](training.json) records counts and hashes. Its proposal outcomes precede the final family filters. The local files below are in `data/scale/training/`. They stay outside Git.

| File | Contents |
|---|---|
| examples.html | Select an example, inspect the highlighted span and expand the complete JSON. |
| sft.jsonl | One user message and one assistant target per supervised family. |
| control.dpo.jsonl | Two differently worded prompts per family, both supporting the same answer. |
| reversal.dpo.jsonl | Two prompts per family with opposite facts and opposite preferred answers. |
| counterfactuals.jsonl | All retained edits, including reserves. Each array contains the reference, wordy draft and light formal draft in that order. |
| decisions.jsonl | Per-source assignment, origin, hashes, edit, review reasons and zero-based row index. |

The two DPO files are alternative experimental arms. Do not concatenate them. Fields such as family and axis are for bookkeeping only. Choose only `messages` for SFT and the `prompt`, `chosen` and `rejected` fields for DPO. No style preferences or detector labels are inferred here. These are local research previews pending human review and rights checks. No model weights were updated.

## Offline replay

Run from the repository root with the original private caches in place. These commands perform no network requests. Missing or changed inputs cause the pipeline to stop.

```sh
export PYTHONPATH=src
python3 scripts/score_scale.py --full
python3 scripts/build_training.py
python3 scripts/view_training.py
python3 -m pytest -q
```

For reproducibility, [the CLI runner](../../../scripts/run_scale.py) used the existing ten judge packets, additional judge indices 10–49 for both services, edit indices 0–24 with the first reviewer and verify indices 0–24 for both services. Re-running those stages without caches uses subscription quota. The included allowances seen for this run do not guarantee that future runs cost zero.
