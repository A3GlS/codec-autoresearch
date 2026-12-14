# S04 · stop intra prediction at an exact match

Registered after seeing the two S03 primary results and before editing or timing the next patch. The previous gain on 4.2 depended on work already avoided on 4.4. See source/encoder/motion.cpp near the existing bcost == 0 return. S03 is retained as a negative result.

New hypothesis. In LookaheadTLD::lowresIntraEstimate, DC wins ties and SATD cannot be negative. After zero DC cost, skip the filter, planar prediction and 10 angular predictions. Also stop after perfect planar and after finding the first perfect angular prediction in the existing order. Keep penalties, intra mode, quantisation and accounting unchanged. This is an intra-only patch against pristine 4.4. Do not include motion changes.

Repeat both S03 primary cases at medium 22 with eight alternating pairs and one discarded warmup. Same 3% per-case threshold, 2% regression warning on moving and river (four pairs each). Preserve the two compatibility probes, identical bytes, readback, TestBench and stress cases. Include an extra six-pair, 100-frame trial on a new slide workload (text and a pointer moving over a near-static canvas) at medium CRF 22. Exploratory, distinct from the two primary workloads. Test elapsed and CPU separately, use the same raw timing logic and no new selection rule. No holdout. Time cap 15 minutes, no external execution.

## Reproduction notes added after the run

The registration above was local, without a public timestamp or independent custodian. This repository packages S04 only. Earlier exploratory motion-search work on 4.2 led to a retest on 4.4, which already has an early zero-cost exit. The combined motion changes saved only about 0.58% and 0.42% elapsed on the two primary cases on 4.4. They were retired. No 4.2 result is attributed to S04.

Use 1920×1080 progressive 50 fps, Main 10, main tier level 4.1, three pool workers and one frame thread. See search.py for exact fixed flags and experiment.py for the ordered run plan. Each pair launches two separate CLI processes serially. Warmup starts patched, first measured pair starts stock, then alternate. Measure monotonic elapsed time around process invocation including I/O and process overhead. CPU sums child user and system seconds. Hash the stream outside the timed interval. Require equal byte counts and SHA-256 throughout each workload including warmups. Retain the final pair for independent FFmpeg header checks and frame hashing. Keep every measured pair including outliers.

| Role | Input | Frames | Preset / CRF | Pairs |
|---|---|---:|---|---:|
| Primary | panel, bars and grid with active inset | 100 | medium / 22 | 8 |
| Primary | editor, generated scrolling text with river inset | 100 | medium / 22 | 8 |
| Exploratory | slides, fixed text and moving pointer | 100 | medium / 22 | 6 |
| Regression | moving, full-frame testsrc2 | 60 | medium / 22 | 4 |
| Regression | river, mist and water | 60 | medium / 22 | 4 |
| Compatibility | tiles, moving pattern on grid | 40 | slow / 18 | 2 |
| Compatibility | scroll, horizontal crop | 40 | fast / 28 | 2 |

The river is a lossy VP9 transcode converted to 10-bit samples. Editor reuses it, so there is only one independent natural source. Synthetic stress tests include 32 combinations of scene and requested settings. x265 disables hierarchical motion estimation at that small resolution. Two extra full-size cases exercise it separately. Requested flags do not guarantee every option was active.

After timing, separate instrumented builds counted SATD calls only inside lowresIntraEstimate. The counter checks block totals, 12 stock calls per block, and equality to the original stream hash. It does not contribute to the timing decision. The release checker additionally validates discarded warmup durations. The original records were read back again after this check was added.
