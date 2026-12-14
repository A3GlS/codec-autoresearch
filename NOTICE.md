# Licensing and credit

Codec Autoresearch distributes the original harness, documentation and changes under GPL-2.0-or-later. See [LICENSE](LICENSE). No warranty.

[intra.patch](intra.patch) modifies source/encoder/slicetype.cpp in [x265](https://github.com/Multicorewareinc/x265/tree/8a37c0476b0399002f45c371bfafaea1c3176838), 14 December 2026. The patch includes upstream context. Preserve the original header and licence when applying it. Upstream copyright (C) 2013–2020 MulticoreWare, Inc. The file credits Gopu Govindaswamy, Steve Borho and Ashok Kumar Mishra. The patch changes lowresIntraEstimate to stop testing modes at zero and defer filtering. No endorsement or upstream acceptance is implied.

Digitura released [Misty river](https://commons.wikimedia.org/wiki/File:Misty_river.webm) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). No video, fonts, executable or x265 archive is bundled.

## S04 contribution record

- Project founder and research director (repository owner) set the research objectives, supplied the local machine and authorised publication.
- OpenAI Codex designed and implemented the experiment and patch, operated the tests and prepared the report. The session identifies the model family as GPT-6. Exact serving snapshot, effort and immutable run identifier are unavailable. Model ranking is ineligible. No independent human review is claimed.
- Independent replication is open. A separate validation program is only one check on the originating run.
