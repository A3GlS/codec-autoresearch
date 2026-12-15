# Four x265 changes together • 15 December 2026

[Search 34 hypotheses](SEARCH.md) · [Download the research archive](research-16.zip) · [Checksum](research-16.sha256) · [Review the ARM patch](arm-half.patch)

**Promising CPU-time result, pending replication.** Four changes produced identical files in these tests. Keep stock as the reference. Neither primary clip passed the original 3% whole-job screen. This exploratory M3 Max test cannot establish a general speedup, energy reduction or benefit to fixed-function HEVC hardware.

## S16 • combined Mac build

We took [x265 4.4](https://github.com/Multicorewareinc/x265/tree/8a37c0476b0399002f45c371bfafaea1c3176838) Main10 and applied [S04](intra.patch), [S09 ARM](S09-ARM.patch) and the joint half and quarter interpolation diff in s10/package/s10/combined/combined.patch. No weighted-row change. TestBench passed on NEON, DotProd and I8MM. The joint filter build has an unused offset parameter warning. Stock and candidate matched byte for byte on 11 small cases and two 150-frame 1080p clips (381 frames each). Fresh FFmpeg readback was unavailable. We reused locked inputs and checked against saved hashes. Every timed run including warmups matched its expected bitstream.

Median paired reductions, positive means less time. Wins count pairs with a reduction.

| Clip | Stock/stock elapsed, CPU | Elapsed | CPU | Wins elapsed, CPU |
|---|---|---|---|---|
| Misty River | −0.53%, −0.09% | 0.89% | 1.53% | 5/8, 7/8 |
| Running Stream | 1.20%, −0.52% | 1.66% | 2.54% | 6/8, 8/8 |

Two production binaries, default threading, veryfast CRF 25, encoder information disabled. Layout and compiler effects remain possible. This is separate from the single-executable interpolation experiment. Six balanced stock/stock pairs per clip had to pass on both clocks before eight balanced treatment pairs. One extra warmup pair per phase was excluded. Limits on absolute median, median absolute and maximum absolute control differences were 2%, 4% and 8%. Each treatment metric required ≥3% median reduction, ≥7 wins and positive medians in both orders on both clips. Running Stream had one 11.10% absolute elapsed difference in treatment. All pairs retained. Same development clips, no holdout or independent replication.

### What the threshold misses

The combined build used less CPU time in 15 of 16 measured pairs, versus 5 of 12 nominal wins when both labels ran stock. CPU reductions appeared with either run order. Median savings by order were 1.38% and 1.77% on Misty River and 2.66% and 2.54% on Running Stream. In a post hoc sensitivity check, dropping any single pair left the median CPU reduction between 1.0950% and 1.9652% on River and 2.4565% and 2.6225% on Stream. These ranges describe sensitivity to one observation. They are not confidence intervals.

Elapsed time improved in 11 of 16 pairs. The stock/stock Running Stream elapsed median was already +1.20% and the treatment median was +1.66%. The controls ran before treatment. Subtracting the two medians would give a false impression of precision. Two familiar clips on one machine cannot represent a population of videos or processors.

The original threshold selects large joint wins. It also filters out candidates that consistently reduce CPU work by a smaller amount. Keep the original decision and track this as a replication lead. In a new study declare CPU time per frame as primary before running, preserve exact output and a separate elapsed-time regression guardrail, use independent content and machines, and report uncertainty across clips and sessions. Measure joules separately. [Independent ARM filter replication](https://github.com/ijdf/codec-autoresearch/issues/4) can help isolate one component.

Run `python3 verify_stack.py` from the repository root. It checks the ZIP, manifest, schedule, hashes recorded for all 64 encodes, pair statistics and decisions without executing archive code. It cannot authenticate the machine or regenerate the original outputs. See the ZIP README for rerun instructions. The archive includes source, logs, failures and data. It excludes media, compiled builds and some nested packages and traces. OMITTED.txt lists missing original manifest entries. Historical instructions and private-stage labels describe earlier work. Use MANIFEST.sha256 for the published subset.

## What to replicate first

[ARM half-pixel patch](arm-half.patch) • Apply alone to the pinned source. Two eight-lane 10-bit NEON luma helpers split the central weight 40 into 32 + 8. For symmetric pair sums a,b,c,d from outside in, each lies in [0,2046]. The remainder 8d + 4b − 11c − a lies in [−24552,24552]. This permits narrower arithmetic with exact rounding. The existing dispatch and scalar reference remain unchanged.

All 20 isolated cases passed the local screen (9.39–33.12% median time reductions), plus 14,400 direct comparisons, primitive checks and paired encodes. Misty River alone showed 3.64% elapsed and 1.81% CPU reductions with six wins each. Running Stream control failed. The separate quarter patch passed 29/40 isolated cases. The joint filters alone showed 1.55% elapsed reduction on Misty River and failed Running Stream control. Never sum these effects.

Use s10/package/README.md, RESULTS.md, NOTICE.md and check.sh. Repeat the direct tests on a second ARM processor and run upstream smoke tests. [S18](S18.md) records the 8/10/12-bit and multilib builds. Report both slow and fast cells, compiler, CPU, dispatch, before/after times and failures. The standalone half-phase change is [draft x265 PR #1084](https://github.com/Multicorewareinc/x265/pull/1084).

## Experiment ledger

Archive paths below are relative to the extracted research-16.zip. Study numbers occasionally overlap across teams.

| Study | Evidence directory | Decision |
|---|---|---|
| [S04](README.md) and Linux replay | vault/s04-linux-x86 | Exact lookahead early exit, primary time goal missed |
| S05 | vault/x265-S05 | Repeated predictions avoided. Panel/editor CPU fell about 3%, wall +0.46%/−0.04% reductions |
| S06 | vault/x265-S06 | S04+S05 plus merge and cache variants. Order-sensitive, desktop losses |
| S07 | vault/x265-S07 | Fused AVX2 replay −9.72% CPU. Whole-job effect below control noise |
| [S08/S09](S09.md) and S10 | vault and s10/package/S10.md | One guest showed 11.92% elapsed reduction. Later identical labels differed by up to 9.877%, so treatment withheld. Physical replication open. ARM audit matched 33,528 cases. Width-eight SAD timing controls failed |
| Mac half, quarter, joint | s10/package | Replicate half first |
| Dot S11 motion C/R/B | dot11/packet/mac and dot11/x265-* | C missed time screen. Keep repeated-point and bridge variants separate |
| Dot S11 interpolation Q/R/G and S12 | dot11/S11-Main10-Interpolation and dot12/S12-Q-AVX2-replication | Q saved 14.91% CPU in filter replay. GCC and Clang correctness only. Explicit AVX-512 bypasses 11/12 paths |
| Dot S11 design | dot11/Codec-* | Flat SAO, zero transform and CDEF pilots missed work gates. [Updated map](SEARCH.md) |
| X05 | dot12/S12-X05-Fused-SAD | 19,029,237 live matches and 28 scored cases. Two unstable stock cases excluded. About 2.1% exposure, park |
| SVT-AV1 A04 and A06 | dot12/S12-SVT-AV1-A04 and s14/S13-SVT-AV1-A06 | 351,178 exact reuses but ≤0.41% CPU exposure. A06 saw 42% overlap but only 18/3,754 eligible CPU samples. Park both |
| Weighted rows | dot12/pack and s14/pack | S13 precursor retired. S14 tested a port. [S15](S15.md) tested actual upstream revisions. Fix by xiujunwang-dev |
| Energy | vault/report, dot12/S12-S09-AC-audit, s14/S13-machine7-meter-evidence | Machine 7 metadata indicated 99 ms power sampling. Protocol requires an interval energy counter. No hosted test or measured joules |

## Credit

ijdf directed the research and provided the Mac. Dot and Astra handoffs retain their individual notices, model reports and uncertainty. OpenAI Codex (GPT-6, exact serving snapshot and effort unavailable) integrated and screened S16 and prepared this edition. See s10/package/NOTICE.md for the standalone ARM work, upstream authors and input credits. Preserve source notices and separate AV1 licences and patent terms. No model ranking or claim of independent review.
