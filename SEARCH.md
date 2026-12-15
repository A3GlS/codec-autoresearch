# Where could an encoder do less work?

[Evidence and decisions](RESEARCH.md) · [Original machine-readable catalogue](catalogue.json)

Start with one row. Follow its source link, measure how often the code runs on your workload and estimate how much of the whole job could disappear. If a helper takes 0.5% of CPU, eliminating half its work can save at most about 0.25% of CPU before overhead. Report that result before investing in a cache.

The Dot S11 research design agent mapped 34 hypotheses to 91 source anchors and 145 parameter combinations. The combinations are designs, including retired ones. Only 57 x265 anchors were independently checked locally. Recheck pins before porting. The December follow-up column supersedes the original queue. A dash means no newer disposition recorded here. Similar ideas may cover different code.

X covers exact x265 work, A covers exact SVT-AV1 work, Q permits changed output and requires separate quality and bitrate evaluation. Q01 is unrelated to the AVX2 interpolation patch nicknamed Q. Keep training clips separate from independent evaluation.

| ID | Hypothesis and first source anchor | Original stage | December follow-up |
|---|---|---|---|
| X01 | [Share horizontal intermediates across adjacent vertical phases](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/motion.cpp#L1777) | profile | — |
| X02 | [Zero-residual certificate before forward transform](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/common/quant.cpp#L397) | retire | Coverage too low |
| X03 | [Pass a final significance certificate into coefficient coding](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/entropy.cpp#L2252) | profile | — |
| X04 | [Memoise immutable source AC energy, not reconstructed energy](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/common/pixel.cpp#L721) | profile | — |
| X05 | [Fuse final interpolation with local distortion accumulation](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/motion.cpp#L1777) | profile | 19,029,237 matches, ~2.1% exposure. Park |
| X06 | [Break band-offset write dependencies with short private histograms](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/sao.cpp#L1774) | profile | — |
| X07 | [Move the existing DC shortcut before full dequantisation](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/common/quant.cpp#L533) | profile | — |
| X08 | [Combine CABAC successor and fractional-cost reads](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/entropy.cpp#L2882) | profile | — |
| X09 | [Cache reference scaling factors, not neighbour vectors](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/common/cudata.cpp#L1806) | profile | — |
| X10 | [Version intra reference borders across mode trials](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/common/predict.cpp#L751) | profile | — |
| X11 | [Fuse 8x8 half-plane average and cost without temporary stores](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/common/lowres.h#L95) | profile | — |
| X12 | [Gate grouped integer motion probes with safe partial sums](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/motion.cpp#L923) | profile | — |
| X13 | [Replace full entropy snapshots by exact touched-context replay](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/entropy.cpp#L1930) | profile | — |
| X14 | [Classify exact flat subtiles instead of whole planes](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/sao.cpp#L729) | retire | — |
| X15 | [Whole-plane exact SAO collapse on reconstructed plateaus](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/sao.cpp#L729) | retire | Coverage too low |
| X16 | [Reuse prediction distortion across equivalent merge candidates](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/analysis.cpp#L3358) | profile | — |
| X17 | [Schedule ready WPP rows by measured dependency slack](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/frameencoder.cpp#L1649) | trace | — |
| X18 | [Commit transform-tree scratch only for chosen descendants](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/search.cpp#L5498) | trace | — |
| X19 | [Prove luma-plus-rate loss before chroma work](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/motion.cpp#L237) | external | Related motion C missed timing gate |
| A01 | [Memoise repeated greedy CDEF choices within one frame](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/enc_cdef.c#L728) | retire | CDEF pilot below CPU gate |
| A02 | [Factor the no-prior-strength CDEF minimisation](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/enc_cdef.c#L728) | paused | — |
| A03 | [CDEF objective as sparse gains over the incumbent](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/enc_cdef.c#L728) | paused | — |
| A04 | [Extend existing transform reuse by ownership epoch](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/product_coding_loop.c#L4674) | trace | ≤0.41% sampled CPU. Park |
| A05 | [Move overlap accounting beyond existing level-one HME](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/motion_estimation.c#L1928) | trace | — |
| A06 | [Reuse temporal-filter prediction rows across refinement](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/temporal_filtering.c#L1442) | trace | 42% overlap, ~0.5% CPU. Park |
| A07 | [Memoise repeated SG projection points during refinement](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/restoration_pick.c#L301) | trace | — |
| A08 | [Carry final significance groups into AV1 coefficient optimisation](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/full_loop.c#L821) | trace | — |
| A09 | [Reduce segment hand-offs and contention](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/enc_dec_process.c#L244) | trace | — |
| Q01 | [Learn regret caps for stage candidate budgets](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/product_coding_loop.c#L8016) | rd-only | — |
| Q02 | [Spend reference search only on uncertain blocks](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/product_coding_loop.c#L3064) | rd-only | — |
| Q03 | [Residual-shape transform budgets](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/product_coding_loop.c#L4706) | rd-only | — |
| Q04 | [Motion-aware temporal-filter spend](https://github.com/AOMediaCodec/SVT-AV1/blob/462771f87694e959cc1d3f9addde23d7015662e3/Source/Lib/Codec/temporal_filtering.c#L152) | rd-only | — |
| Q05 | [Regret-limited x265 CU depth budget](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/analysis.cpp#L4167) | rd-only | — |
| Q06 | [Allocate fixed compute across a GOP, not evenly per frame](https://github.com/Multicorewareinc/x265/blob/8a37c0476b0399002f45c371bfafaea1c3176838/source/encoder/frameencoder.cpp#L509) | rd-only | — |

## Try a bounded study

Download [the evidence archive](research-16.zip) and extract it. In the directory containing catalogue.json run `python3 -B tests.py` and `python3 plan.py --expand X01`. Read RESEARCH.md there as a historical design memo. The planner estimates exposure from assumptions. Only a measured run can establish a result.

For a first contribution, profile X01 on a different public clip. Supply the profile denominator, repeated-work count and estimated cache footprint before writing a patch. [Report your protocol and result](https://github.com/ijdf/codec-autoresearch/issues/new) including a failed control, negative result or an unexpected bottleneck. Follow [the project rules](PROGRAM.md) and [credit every contributor](CONTRIBUTING.md).
