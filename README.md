# Talk Like a Human

The first run targets one Inkling rewrite per draft. Compare it with EcoHuman-1 on the same unseen drafts. Count a success only when Pangram labels the whole rewrite human and review finds no change in meaning. Keep every attempt in the denominator.

For a quick training-data check, run `PYTHONPATH=src python3 scripts/web_batch.py` once with the local training cache. Select the 20 TXT files in `runs/pangram/web-01/` together in the [Pangram dashboard](https://www.pangram.com/dashboard). Leave similarity checking off. The CSV alongside the folder maps the ten draft/original pairs and estimates web credits. These are training examples, so exclude them from the final comparison.

**[Inkling preflight and bias audit](reports/preflight/README.md)** · [Fireworks integration](docs/fireworks.md)

**[Full review of 500 pairs](reports/scale/full/README.md)** · [Counterfactual results](reports/scale/full/README.md#counterfactual-results) · [Review procedure](reports/scale/full/methods.md)

**[Initial 500-source pilot](reports/scale/README.md)** · [Full methods](reports/scale/methods.md) · [1,000 automatic checks and 200 masked draft assessments](reports/scale/screen.csv)

**[Generator comparison](reports/generators/README.md)** · [Explore 300 drafts side by side](reports/generators/index.html) · [25 paired candidates](reports/generators/paired-shortlist.jsonl)

An offline evaluation harness and training-data builder for one-pass, fact-preserving rewriting. [Read the $0 pilot report](reports/pilot/README.md) for results on 25 synthetic passages, the review reasons and why scaling is premature.

**Implemented** — Local generation, reviewed SFT and matched preference exports, benchmark import, leakage checks, lexical triage, resumable inference, blind review and paired bootstrap intervals. The optional Fireworks runner supports supervised training and matched DPO. Hosted detector calls remain outside the integration. See [budget](docs/budget.md) for estimates.

## Replay without accounts

Use Python 3.11+ from the repository root. The runtime uses the standard library. Tests require pytest. No commands in this block contact a service.

```sh
export PYTHONPATH=src
python3 -m talklikeahuman eval --out runs/fixtures
python3 -m talklikeahuman eval --suite dev --provider copy --out runs/copy
python3 -m talklikeahuman blind --items benchmarks/dev.jsonl \
  --a runs/copy/predictions.jsonl --b reports/dev/predictions.jsonl --out runs/blind
python3 -m pytest -q
```

Keep `key.jsonl` private. Give reviewers just `packet.jsonl`. Save a rated copy with choice `left`, `right` or `tie` for naturalness, plus boolean `left_factual` and `right_factual` for source fidelity. Score with `python3 -m talklikeahuman compare --key runs/blind/key.jsonl --ratings runs/blind/rated.jsonl`. Output triples give the lower 95% bound, mean and upper bound for B minus A fidelity and B preference with half credit for ties. The bootstrap resamples whole families, weighting each family equally.

Custom replay supports `--suite jsonl --file FILE` with string fields `id,draft,text` and optional `family,status`, or `--suite csv --file FILE` with `sample_id,input_text,output_text`. Run IDs are output directories. Use a new directory after changing model, prompts or inputs. A resumed run keeps its original outcomes including failures. Offline checks flag surface changes and cannot certify semantic fidelity.

## Rebuild pilot datasets

Download the [public Slashy Prose test](https://labs.slashy.com/prose-test.json) once. The builder verifies its pinned hash and reserves the originals, drafts and replies. The benchmark is excluded from training. No private drafts are sent. The external file stays out of git.

```sh
export PYTHONPATH=src
mkdir -p data
curl -fsS https://labs.slashy.com/prose-test.json -o data/prose-test.json
python3 -m talklikeahuman build --out runs/rebuild
python3 -m talklikeahuman eval --suite prose --provider copy --out runs/prose-copy
```

The builder writes SFT messages, control and reversal preference records, selection decisions, audits and metrics. Choose one preference file per experiment. Control and treatment share style comparisons. The second factual item in each treatment family changes one source fact and swaps the two labels. Raw inputs and verdicts live in [pilot/](pilot). The [original outputs](reports/pilot/) are included for comparison.

## Generate new candidates

Use an existing local Ollama installation with `llama3.2:3b` already downloaded. Start `ollama serve` if needed. Only the named local model on IPv4 loopback is used. The optional `--port` defaults to 11434. No cloud fallback or API keys. Use a fresh directory for new runs.

```sh
export PYTHONPATH=src
python3 -m talklikeahuman generate --folder pilot --out runs/new
python3 -m talklikeahuman review --folder pilot --out runs/new
python3 -m talklikeahuman eval --suite dev --provider local --out runs/local-dev
```

Alternatively, `python3 -m talklikeahuman requests --out runs/requests.jsonl` prepares a local request packet for another generator such as Gemini or Codex. It does not invoke that service. Only share permitted material. Keep IDs and hashes intact, fill each `text` with the response to `prompt`, then run `python3 -m talklikeahuman review --answers runs/answers.jsonl --model MODEL_ID --out runs/imported`. Imported usage is unknown. External tools may consume quotas.

Start a new corpus with the [source TSV schema](pilot/sources.tsv). Each row is one independent family. Split SFT, fact and style roles in advance. Use an unambiguous old/new edit for factual twins. Before building, complete the generated review TSV with `ok` or a rejection reason in every cell, and fill provenance, reviewer and allowed uses. A separate optional `repairs.tsv` contains reviewed replacements. Style rows need a faithful but less natural alternative in `style.tsv`. Review every edit for consistency. Use `python3 -m talklikeahuman build --folder runs/new --out runs/new/export` for a completed review.

The checked-in pilot uses synthetic material. No external human text is labeled as training data. The lexical checks, small development suite and single-model judgments are provisional.
