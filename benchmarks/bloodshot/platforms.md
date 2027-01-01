# Velvet MP3 on Apple silicon and Linux

![Velvet MP3 speedups for Blood relative to Rust on an M2 Max and i7-13700K](velvet-speed-mac-linux.png)

The baseline on each machine was the portable Rust CPU encoder at [94bcb2e](https://github.com/marcoarment/velvet-mp3/commit/94bcb2e261e10236eab10860f228e99c382c0f43), before the 0.1.1 changes. Both machines ran the [same Blood port](https://github.com/phren0logy/velvet-mp3/commit/8e3eb0f3f03e0bf602e1267d6f07202b0b392f1e). Speedups compare the two encoders on the same hardware. The two machines have different core counts and were also doing other work.

| Machine | Single-thread cycles | Elapsed time with all logical cores |
|---|---:|---:|
| MacBook Pro, Apple M2 Max | 1.196× | 1.624× (12 threads) |
| [Linux, Intel i7-13700K](README.md#measurements) | 1.528× | 2.171× (24 threads) |

## Mac measurements

The 16-inch 2023 MacBook Pro ran native arm64 builds on macOS 27.4. It had 32 GB of memory, eight performance cores and four efficiency cores. The builds used Blood 0.0.29 with Apple Clang 21 and Rust 1.82.0 with the default Cargo features. The [extended comparison](../../tools/check-blood.py) matched all 193 files byte for byte. All 82 Blood tests and eight CLI tests passed.

Each workload used a generated 30-second clip, a warmup pair and six timed pairs at `nice -n 15`, alternating execution order. All 252 benchmark encodes, including warmups, passed byte checks. Each speedup is the median of the paired Rust/Blood ratios. MAD is the median absolute deviation of those ratios. The headline figures are medians across the nine workloads.

### One thread, million CPU cycles

The timed runs used `/usr/bin/time -l`. All 54 pairs passed the [same-core-type filter](../../tools/compare.py) based on cycles per CPU second. The Rust and Blood columns show separate medians.

| Clip | Mode | Rust | Blood | Speedup | MAD |
|---|---|---:|---:|---:|---:|
| Music | CBR 128 | 1154.45 | 967.90 | 1.194× | 0.011 |
| Music | ABR 128 | 1009.47 | 800.38 | 1.260× | 0.004 |
| Music | VBR 2 | 691.04 | 611.10 | 1.128× | 0.002 |
| Voice | CBR 128 | 828.19 | 639.59 | 1.296× | 0.011 |
| Voice | ABR 128 | 720.18 | 550.55 | 1.303× | 0.012 |
| Voice | VBR 2 | 477.48 | 400.35 | 1.196× | 0.011 |
| Noise | CBR 128 | 1196.27 | 1002.48 | 1.190× | 0.006 |
| Noise | ABR 128 | 1244.58 | 990.78 | 1.260× | 0.009 |
| Noise | VBR 2 | 722.37 | 667.57 | 1.086× | 0.006 |

### Twelve threads, elapsed milliseconds

The [wall-time benchmark](../../tools/compare-blood.py) includes process startup and file I/O. The voice VBR workload had the widest spread in speedup.

| Clip | Mode | Rust | Blood | Speedup | MAD |
|---|---|---:|---:|---:|---:|
| Music | CBR 128 | 81.41 | 59.96 | 1.361× | 0.004 |
| Music | ABR 128 | 66.11 | 40.65 | 1.627× | 0.011 |
| Music | VBR 2 | 53.57 | 33.24 | 1.624× | 0.025 |
| Voice | CBR 128 | 68.93 | 46.38 | 1.490× | 0.011 |
| Voice | ABR 128 | 54.30 | 29.94 | 1.815× | 0.017 |
| Voice | VBR 2 | 47.96 | 24.52 | 1.900× | 0.101 |
| Noise | CBR 128 | 80.47 | 58.03 | 1.391× | 0.009 |
| Noise | ABR 128 | 76.67 | 45.46 | 1.695× | 0.026 |
| Noise | VBR 2 | 50.73 | 33.06 | 1.531× | 0.004 |

## Repeat on a Mac

After [building both binaries](../../blood/README.md#check-correctness-and-speed), run from the repository root. The first benchmark uses the repository's native macOS cycle comparison. Its printed ratio is Blood/Rust, the reciprocal direction of the speedups above. Use the individual paired ratios when computing a median.

```sh
python3 tools/check-blood.py --extended
python3 tools/compare.py target/release/velvetmp3 blood/velvetmp3 --on local --repeat 1 --pairs 6 --priority 'nice -n 15' --modes='-b 128,-a 128,-V 2'
nice -n 15 python3 tools/compare-blood.py --threads 12 --repeat 6
```

To render the [chart source](velvet_platforms.blood) in the [same Bloodshot checkout](README.md#render-again), copy it to `src/examples/flagship/`, run `./scripts/bloodshot verify velvet_platforms`, then run `./target/velvet_platforms --still target/velvet-speed-mac-linux.png --at f0`.
