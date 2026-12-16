# Codec Autoresearch

We test small changes to open-source encoders, decoders and compression libraries. The goal is to make everyday software do less work on hardware people already own. Coding agents propose changes. Reproducible tests decide what holds up. We publish failed controls and regressions alongside promising results.

**[Rust PNG decoder study](S24.md)** · 100 fewer reallocation requests across 140 decodes of public images. Includes a regression test, the patch and a runnable replication kit. Timing remains unresolved.

**[Run a bounded experiment](PROGRAM.md) · [Pick a task](https://github.com/ijdf/codec-autoresearch/issues) · [Contribution and credit](CONTRIBUTING.md)**

## x265 contributions • 15 December 2026

* **[Fewer multiplies, slower filter](S22.md)** — A DeepSeek proposal was exact but took 26–29% longer in two isolated ARM tests. Includes the failed controls from two other trials.
* **[Three inputs for 42 filter mutations](S21.md)** — Run the ARM64 arithmetic checks without video. Includes separate 4K Main10 correctness evidence for draft #1084.

* **[Weighted-row regression test](https://github.com/xiujunwang-dev/x265/pull/1)** — The [author of x265 #1062](https://github.com/Multicorewareinc/x265/pull/1062#issuecomment-7725069684) independently reproduced the issue, confirmed the fix and reported all 12,416 test comparisons passed. At their request we submitted the [test](S15.md) to their fix branch. Credit for the encoder fix belongs to xiujunwang-dev.
* **[Main10 NEON optimisation, draft #1084](https://github.com/Multicorewareinc/x265/pull/1084)** — A one-file change to two ARM interpolation helpers. The [per-shape measurements](arm-timings.txt) cover one M3 Max. Whole-encoder performance remains open.

**Replicate on your hardware** · [Physical Linux AVX2, Q vs Q16](https://github.com/ijdf/codec-autoresearch/issues/5) · [A second ARM processor](https://github.com/ijdf/codec-autoresearch/issues/4) · [Linux weighted-row test](https://github.com/ijdf/codec-autoresearch/issues/1)

## Latest research

**[S18 · Which x265 filters get faster?](S18.md)** On one M3 Max, 24 of 25 new rectangular cases cleared the filter screen. One control was too noisy. The full-encoder effect is still open. [Review the measurements](arm-timings.txt) or [test stock vs Q vs Q16 on physical AVX2 hardware](S18.md#physical-avx2-replication). Run `python3 verify_s18.py` to check the saved records.

**[S16 · Four changes together](RESEARCH.md)** — 381 frames per build matched byte for byte. CPU time fell in 15 of 16 measured pairs on one Mac. Median CPU reductions were 1.53% and 2.54%. Elapsed time was noisier. The original 3% target was missed. Independent replication welcome. [Browse 34 research ideas](SEARCH.md), [download the evidence and negative results](research-16.zip) or [replicate the ARM half-pixel patch](arm-half.patch). Run `python3 verify_stack.py` to audit the paired results.

[**S15 · A one-row x265 regression test**](S15.md) — On Apple Silicon we reproduced an unexpected dependency on temporary pixel values and confirmed that xiujunwang-dev’s [PR #1062](https://github.com/Multicorewareinc/x265/pull/1062) removed it in the tested cases. Includes 108 production encodes, 24 diagnostic runs and a proposed standalone test. **Linux replication wanted.**

Check the saved evidence locally with Python 3. No network or native build required after cloning.

```sh
python3 verify_s15.py
python3 verify_s09.py
```


[**S09 · ARM and x86 edge statistics**](S09.md) — On one M3 Max, four routines took 12–28% less time in grouped tests. Whole-encoder timing was inconclusive. A separate AVX2 patch reduced elapsed time by 11.92% on one 96-frame, single-core virtual-machine test. Physical replication is open.

[View the evidence and failed controls](S09.md) · [Choose a replication task](REPLICATION.md) · [Check the arithmetic](verify_s09.py)

## S04 · Exact lookahead

Can an encoder do less work and still produce exactly the same video file? This first experiment tests a small change to [x265 4.4](https://github.com/Multicorewareinc/x265/tree/8a37c0476b0399002f45c371bfafaea1c3176838). It includes the [patch](intra.patch), [protocol](PROTOCOL.md), [raw timings and checks](results.json) and [operation counts](work.json).

**S04 · 14 December 2026 · primary target missed.** The two primary workloads took 1.46% and 1.75% less elapsed time on one Apple M3 Max. The target was at least 3% on each. An exploratory slide presentation took **4.56% less elapsed time** across six paired trials (median), with identical HEVC bytes. The one natural clip was effectively flat. Independent replication is needed.

## Why stop at zero?

Before encoding a frame, x265 estimates how well it can predict small blocks from nearby pixels. In one lookahead routine, stock x265 checks 12 predictions per block. Its error score (SATD) cannot go below zero, and the first prediction wins ties. Once a prediction scores zero, the rest cannot change the winner. The patch stops there and delays filtering until it is needed.

## All timing results

| Workload | Stock s | Patched s | Elapsed reduction | CPU reduction | Faster pairs |
|---|---:|---:|---:|---:|---:|
| panel | 1.508 | 1.484 | +1.46% | +2.64% | 7/8 |
| editor | 1.803 | 1.774 | +1.75% | +1.82% | 8/8 |
| slides | 1.229 | 1.182 | +4.56% | +4.93% | 6/6 |
| moving | 1.970 | 1.943 | +1.00% | +1.60% | 3/4 |
| river | 2.323 | 2.310 | +0.21% | +0.70% | 2/4 |
| tiles | 1.852 | 1.822 | +1.61% | +1.22% | 2/2 |
| scroll | 1.077 | 1.041 | +3.36% | +2.95% | 2/2 |

Seconds are separate medians. Percentages are the median of 100 × (1 − patched / stock) within each pair. Positive means less time. All runs included one unscored warmup pair. The panel includes a 27.65% slowdown in one pair. No outliers were removed. Clips last 0.8 to 2 seconds. Startup, scheduling and I/O matter at this scale. The last two rows check compatibility only.

All 34 measured pairs and seven warmup pairs matched byte for byte. FFmpeg independently read back both final streams per workload. Another 32 small cases and two full-size hierarchical motion estimation cases matched. Both builds passed x265 primitive tests. These checks cover the tested cases only. No hardware decoder, Apple VideoToolbox or Quest was tested. There is no bitrate saving in identical streams. Neither energy nor emissions were measured.

### Work avoided in one routine

A separate untimed run counted calls to the prediction error function. Each instrumented output had to match the original timing run. These percentages apply only to that function inside lowresIntraEstimate.

| Workload | Stock calls | Patched calls | Calls avoided |
|---|---:|---:|---:|
| panel | 9,792,000 | 3,709,091 | 62.12% |
| editor | 9,792,000 | 5,386,444 | 44.99% |
| slides | 9,792,000 | 1,381,281 | 85.89% |
| moving | 5,875,200 | 1,174,241 | 80.01% |
| river | 5,875,200 | 5,670,623 | 3.48% |
| tiles | 3,916,800 | 1,568,484 | 59.95% |
| scroll | 3,916,800 | 836,234 | 78.65% |

## Check the evidence offline

From the repository root on macOS or Linux with Python 3.9+, run

```sh
python3 -m unittest discover -v
python3 report.py
```

This recomputes the tables and checks consistency. It cannot authenticate the originating machine or replace a rerun.

## Reproduce on Apple silicon

Use a fresh checkout with about 8 GB free. The original environment used macOS 27.3, Apple clang 21, CMake 4.4.2, Git, Python 3.9.6 and FFmpeg 7.1 with drawtext and trace_headers. The build uses xcrun and expects CMake in /opt/homebrew/bin. The text scenes use the system Menlo font. Different fonts or FFmpeg builds may produce different pixels. Compare input hashes before pooling results.

Download the [pinned x265 ZIP](https://github.com/Multicorewareinc/x265/archive/8a37c0476b0399002f45c371bfafaea1c3176838.zip) and [Digitura’s original Misty river WebM](https://upload.wikimedia.org/wikipedia/commons/3/3d/Misty_river.webm) outside the checkout. Both are SHA-256 checked. Review code before running. The commands build native software.

```sh
archive="$HOME/Downloads/x265-8a37c0476b0399002f45c371bfafaea1c3176838.zip"
python3 experiment.py "$archive" "$HOME/Downloads/Misty_river.webm"
python3 report.py runs/local.json
# Optional separate instrumented rebuild
python3 count_work.py "$archive"
python3 report.py runs/local.json runs/count/work.json
```

The fixed runner stops on a mismatch and reserves existing output folders. The two .txt files are literal text rendered in the editor scene. They moved from inputs/ to the repository root for this release. The release build script also checks the final source hash. Original timings remain unchanged.

## Help replicate

The next test is longer, independently sourced screen recordings and natural video on another machine, including x86. See [contributing](CONTRIBUTING.md) and [credit and licensing](NOTICE.md). S04 remains a development result with no holdout, leaderboard credit or upstream submission. GPL-2.0-or-later.
