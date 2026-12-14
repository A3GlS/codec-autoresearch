# Licensing and credit

Based on [codec-autoresearch](https://github.com/ijdf/codec-autoresearch/tree/23ea31e610abf06fcfd95a8285bfc3f5093dd33d). This packet's original work is GPL-2.0-or-later, without warranty. See LICENSE. The changes and supporting experiment were prepared on 14 December 2026. This is AI-assisted exploratory work directed by the project owner, not an upstream release, hardware certification, model ranking or independent validation.

The patch contains context from [x265](https://github.com/Multicorewareinc/x265/tree/8a37c0476b0399002f45c371bfafaea1c3176838). Preserve its original licence, copyright and credits when applying.

* source/common/x86/asm-primitives.cpp, copyright 2013–2020 MulticoreWare, Inc.; credited authors Steve Borho, Praveen Kumar Tiwari, Min Chen. The new implementation collects exact Main10 edge statistics with AVX2 masks and reductions; it retains the existing SSE4 path for narrow widths.

No video, raw pixel traces, binaries or x265 source archive are bundled. The [CC0](https://creativecommons.org/publicdomain/zero/1.0/) development sources are [Misty river](https://commons.wikimedia.org/wiki/File:Misty_river.webm) (Digitura), [Running Stream Of Water](https://commons.wikimedia.org/w/index.php?title=File:Running_Stream_Of_Water.webm&oldid=954948897) (jLasWilson, Pixabay 2891 via Wikimedia Commons) and [Screencast of Cfait v0.4.1 (GUI)](https://commons.wikimedia.org/w/index.php?title=File:Screencast_of_Cfait_v0.4.1_%28GUI%29.webm&oldid=1274533411) (Trougnouf). Corpus staging scripts and metadata are from companion project work. Reserved references in the manifest are metadata only; no reserved files were obtained or processed.

## S09 x86 follow-up

The above credits are preserved from S08. S09 scripts, tests and supporting records are GPL-2.0-or-later, without warranty. Prepared 14 December 2026 as an AI-assisted, unranked study for the project owner. Archive lock: x265-S08-sao-avx2.zip SHA-256 b8f3e0f57c0e49b93927579cba531c3929d8ea16f2b16079e1e8cb30fea197de. No public submission or upstream endorsement is implied.

New animation test: *[Sintel trailer](https://durian.blender.org/news/sintel-teaser/)*, © copyright Blender Foundation | www.sintel.org, [project licence and credits](https://durian.blender.org/sharing/), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [Source MP4](https://download.blender.org/durian/trailer/sintel_trailer-1080p.mp4), SHA-256 34bbd52a4b89fdf63c8ace50b268da26653a59508288100cd3c23de276db7931. Local processing for codec evaluation only: zero-based frame range 432–731 inclusive, no audio, no interpolation, 24 fps reinterpreted at 50 fps, 1080p YUV420 upconverted to 10-bit, HEVC test transcodes. The test packet redistributes no imagery, footage, sound or pixel traces.

Native10 is a deterministic procedural levels diagnostic in native.py. It has no photographic input. Neither the synthetic nor the trailer clip is claimed to be a representative sample of consumer footage. The three earlier fixtures span previously used material.
