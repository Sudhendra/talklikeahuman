# Astra4 development pilot

[Protocol](../../docs/original-idea.md) · [Four briefs](briefs.tsv) · [Runner](../../scripts/astra.py)

All four original drafts come from Astra 6.3 High in one call. Each subsequent call handles one round for one group in a fresh context. Both groups get the original, their own last text and the same instruction, including the Pangram goal. Only the feedback group sees scores. We record the percentages and scope of the detector marks as text. The control gets the same number of revisions per draft. Scan only its endpoint. No personal writing samples enter the experiment.

## Local workflow

Run from the repository root with `PYTHONPATH=src`. All artifacts are in the ignored `runs/astra4/` directory. Fresh generation requires explicit `--execute` and an included CLI subscription. Keep each completed response. An interrupted call needs inspection of the saved log before recovery. Never discard an unfavorable response.

1. Run `python3 scripts/astra.py draft --balance N --execute` with the current included credit count. Save the original claims in `claims.json` as one string per ID, before revision.
2. Check only the listed texts in the browser. Confirm the displayed cost, keep similarity off and verify the exact text. Never exceed 60 included pilot credits or reduce the remaining balance below 90. Record the reports with `python3 scripts/astra.py record --report PATH`. Supply an array of objects with name (file stem), words, ai, assisted, human (integer percentages), spans (scope or exact highlighted text), version and credits. Match each report to the text before recording it.
3. Run `python3 scripts/astra.py feedback --balance N --execute` and repeat the browser step until complete. Run `python3 scripts/astra.py control --balance N --execute` for matched revisions. A control round can be prepared once the previous feedback round is scored. Exact duplicates reuse their reports.
4. Run `python3 scripts/astra.py blind` once all candidates exist. Share only `review.txt` with the independent reviewer. Keep `review-key.json` separate. Save the JSON response as `ratings.json`. Run `python3 scripts/astra.py score` after all required reports arrive. Missing scores block the summary.
5. Inspect `history.jsonl`, `summary.json`, `preview.sft.jsonl` and `preview.dpo.jsonl`. These four families and every derivative are development only. Previews illustrate the export format and must stay outside training. Collect new training families separately.
