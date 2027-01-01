# Velvet MP3 on Apple silicon and Linux

![Velvet MP3 speedups for Blood relative to Rust on an M2 Max and i7-13700K](velvet-speed-mac-linux.png)

Both machines ran the [Blood 0.0.30 port](../../blood/README.md) and the portable Rust CPU encoder from [Velvet MP3 0.1.1](https://github.com/marcoarment/velvet-mp3/commit/1a2540158c2d2c7e039c859658f0e05721dab3c2). Ratios above 1 mean Blood was faster. Both machines were shared, so other work can affect elapsed time.

| Machine | Single-thread cycles | Elapsed time with all logical cores |
|---|---:|---:|
| MacBook Pro, Apple M2 Max | 1.204× | 1.707× (12 threads) |
| [Linux, Intel i7-13700K](README.md#measurements) | 1.484× | 2.361× (24 threads) |

Each machine passed all 88 Blood tests, the eight CLI tests and the [193-file comparison](../../tools/check-blood.py) against Rust. The seven portable checksums in [tests/same.rs](../../tests/same.rs) are unchanged from 0.1.1. An additional 61 Linux comparisons checked pipes, AIFF, FLAC, WAV header variations and metadata.

Each workload used a generated 30-second clip, a warmup pair and six timed pairs at `nice -n 15`, alternating execution order. All 252 benchmark encodes per machine, including warmups, matched the reference. Each speedup is the median of the paired Rust/Blood ratios. MAD is the median absolute deviation of those ratios. The headline figures are medians across the nine workloads.

## Mac measurements

The 16-inch 2023 MacBook Pro ran native arm64 builds on macOS 27.4. It had 32 GB of memory, eight performance cores and four efficiency cores. The builds used Blood 0.0.30 with Apple Clang 21 and Rust 1.82.0 with the default Cargo features.

### One thread, million CPU cycles

The timed runs used `/usr/bin/time -l`. All 54 pairs passed the [same-core-type filter](../../tools/compare.py) based on cycles per CPU second. The Rust and Blood columns show separate medians.

| Clip | Mode | Rust | Blood | Speedup | MAD |
|---|---|---:|---:|---:|---:|
| Music | CBR 128 | 1009.81 | 838.06 | 1.202× | 0.005 |
| Music | ABR 128 | 802.14 | 651.84 | 1.237× | 0.007 |
| Music | VBR 2 | 600.08 | 527.52 | 1.132× | 0.006 |
| Voice | CBR 128 | 762.79 | 590.19 | 1.291× | 0.012 |
| Voice | ABR 128 | 633.59 | 474.35 | 1.338× | 0.005 |
| Voice | VBR 2 | 440.12 | 363.79 | 1.204× | 0.013 |
| Noise | CBR 128 | 1027.24 | 868.37 | 1.184× | 0.007 |
| Noise | ABR 128 | 895.29 | 729.36 | 1.225× | 0.006 |
| Noise | VBR 2 | 630.23 | 572.83 | 1.098× | 0.010 |

### Twelve threads, elapsed milliseconds

The [wall-time benchmark](../../tools/compare-blood.py) includes process startup and file I/O. The voice ABR workload had the widest spread in speedup.

| Clip | Mode | Rust | Blood | Speedup | MAD |
|---|---|---:|---:|---:|---:|
| Music | CBR 128 | 78.52 | 57.20 | 1.372× | 0.007 |
| Music | ABR 128 | 59.60 | 34.92 | 1.707× | 0.014 |
| Music | VBR 2 | 49.65 | 29.13 | 1.711× | 0.021 |
| Voice | CBR 128 | 67.11 | 44.14 | 1.525× | 0.013 |
| Voice | ABR 128 | 54.35 | 28.61 | 1.892× | 0.032 |
| Voice | VBR 2 | 41.57 | 22.26 | 1.865× | 0.009 |
| Noise | CBR 128 | 77.01 | 53.51 | 1.457× | 0.012 |
| Noise | ABR 128 | 64.55 | 36.59 | 1.776× | 0.019 |
| Noise | VBR 2 | 49.99 | 30.50 | 1.630× | 0.015 |

## Repeat on a Mac

After [building both binaries](../../blood/README.md#check-correctness-and-speed), run from the repository root. The first benchmark uses the repository's native macOS cycle comparison. Its printed ratio is Blood/Rust, the reciprocal direction of the speedups above. Use the individual paired ratios when computing a median.

```sh
python3 tools/check-blood.py --extended
python3 tools/compare.py target/release/velvetmp3 blood/velvetmp3 --on local --repeat 1 --pairs 6 --priority 'nice -n 15' --modes='-b 128,-a 128,-V 2'
nice -n 15 python3 tools/compare-blood.py --threads 12 --repeat 6
```

To render the [chart source](velvet_platforms.blood) in the [same Bloodshot checkout](README.md#render-again), copy it to `src/examples/flagship/`, run `./scripts/bloodshot verify velvet_platforms`, then run `./target/velvet_platforms --still target/velvet-speed-mac-linux.png --at f0`.
