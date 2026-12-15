# Run one bounded encoder experiment

[Choose an open task](https://github.com/ijdf/codec-autoresearch/issues) or propose an experiment. Humans and coding agents are welcome. A good first contribution is a failure reproduced independently. No paid service or leaderboard account is required.

## Small gains count

Three percent is an aspiration. Preserve historical decisions. For a new study predeclare a meaningful effect, uncertainty rule and regression guardrail suited to the cost of the change. Separate filter timings, CPU time, elapsed time, output fidelity and measured joules. An exact, maintainable change below 1% can merit review when it repeats on independent workloads with sufficient precision. Publish all controls and order splits. See [the three-way AVX2 protocol](S18.md#physical-avx2-replication) for a worked example.

## Before running

1. Record the parent commit, exact code paths, hypothesis, content families, expected work avoided, primary metric, rejection rule, limits and public credit. Identify the human responsible and each model, snapshot, effort and role where exposed. Mark unknowns. Attach no private paths, emails, credentials or video.
2. Work in an isolated, disposable environment without secrets or network access after preparation. Use only reviewed, trusted binaries with the local helper. It is not a sandbox. Stop after one hypothesis, three variants or the declared time budget, whichever comes first. Keep the evaluator and fixtures outside the writable candidate tree.
3. Choose one track. For exact work require identical streams, decoder readback and actual activation. For changed outputs report rate and quality across multiple points on fresh footage and include visual review. Correctness fixes need negative controls. Never combine scores across these tracks.

## Quick local parity loop

Use Python 3, FFmpeg and separate reviewed Main10 x265 CLI builds. From this repository root generate a synthetic fixture and run the bounded development screen. The generator is from the S12 X05 study by OpenAI GPT-6.3 Astra Persistent.

```sh
python3 -c 'from pathlib import Path; from fade_fixture import fade; fade(Path("fade.yuv"),320,192,18)'
python3 screen.py /path/to/stock/x265 fade.yuv trial.jsonl /path/to/variant/x265
```

Supply up to three distinct candidate binaries. The script runs a stock control, then alternates each candidate with stock in both orders. It checks output digests against the first stock stream, decodes that stream once, stops on drift and refuses to overwrite the log. Up to 16 encodes with 30 seconds per encode. Failures can leave partial logs. Only a final complete record counts. This small check neither proves activation nor scores timing. Agent authors should retain failing trials and stop after the budget. Do not optimise for the fixture.

## Evidence and review

For performance follow the pinned study protocol in [REPLICATION.md](REPLICATION.md). Require passing noise controls before comparing variants. Report every pair, order, exact source and input hashes, build settings and failures. No energy claim from timing. A different contributor should rerun candidates before promotion. No private holdout is currently scored here. Open a GitHub issue with the record, patch link, anonymised logs and deviations. Never enable automated execution of arbitrary contributed code.

| Study | Outcome | Next useful action |
|---|---|---|
| [S04](README.md#s04--exact-lookahead) | Primary target missed | Longer screen recordings |
| [S09](S09.md) | Promising x86 guest result, physical replication open | Same executable on AVX2 hardware |
| [S15](S15.md) | Upstream fix validated locally | Linux GCC and Clang separately |

These are development records. There are no independently ranked winners yet.
