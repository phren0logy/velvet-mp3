# Velvet MP3 speed comparison

[Compare the M2 Max MacBook Pro and Intel Linux results](platforms.md) for all nine workloads. The film below shows the Linux run.

The reference is the Rust CPU encoder at [Velvet MP3 0.1.1](https://github.com/marcoarment/velvet-mp3/commit/1a2540158c2d2c7e039c859658f0e05721dab3c2), built with `cargo build --release`. The [Blood 0.0.30 build](../../blood/README.md#build-and-run) used Clang 22. The Intel Core i7-13700K ran Linux with Rust 1.100.1.

[Play the 12-second film](velvet-speed.mp4) or [open the full-size chart](velvet-speed.png). The [Bloodshot source](velvet_speed.blood) contains the benchmark snapshot and waveform, so rendering requires no audio files.

The opening race illustrates one workload, the synthetic voice clip at 128 kbps ABR with 24 threads. Each playhead moves at a constant rate over the measured median time, slowed down 60×. The waveform shows RMS amplitude in 1/6-second windows. The animation is silent.

The chart shows the median of six paired Rust/Blood ratios per workload. This is why the 2.720× voice result differs slightly from dividing the two median times in the opening shot. The headline values are medians across the nine workloads. All encodes were checked byte for byte. The shared machine's other work can affect elapsed time.

## Measurements

The [local benchmark](../../tools/compare-blood.py) alternated execution order after a warmup. The following commands reproduce the two configurations on Linux with perf and CPU 4 available. MAD is the median absolute deviation of the paired ratios.

```sh
nice -n 15 taskset -c 4 python3 tools/compare-blood.py --cycles --threads 1 --repeat 6
nice -n 15 python3 tools/compare-blood.py --threads 24 --repeat 6
```

```text
clip  mode  threads  Rust_Mcycles  Blood_Mcycles  paired_speedup  MAD
music.wav  -b 128  1  1529.56  1085.34  1.409x  0.001
music.wav  -a 128  1  1203.11  810.80  1.484x  0.010
music.wav  -V 2  1  903.20  638.34  1.415x  0.003
voice.wav  -b 128  1  1147.02  736.79  1.559x  0.006
voice.wav  -a 128  1  977.55  581.92  1.678x  0.005
voice.wav  -V 2  1  640.63  412.68  1.550x  0.002
noise.wav  -b 128  1  1610.17  1123.83  1.432x  0.005
noise.wav  -a 128  1  1422.80  931.59  1.527x  0.004
noise.wav  -V 2  1  990.23  715.99  1.384x  0.002

clip  mode  threads  Rust_ms  Blood_ms  paired_speedup  MAD
music.wav  -b 128  24  71.34  41.99  1.683x  0.055
music.wav  -a 128  24  51.81  22.24  2.361x  0.022
music.wav  -V 2  24  43.45  18.67  2.325x  0.123
voice.wav  -b 128  24  60.83  30.91  1.947x  0.079
voice.wav  -a 128  24  46.92  17.29  2.720x  0.071
voice.wav  -V 2  24  40.64  15.16  2.749x  0.110
noise.wav  -b 128  24  62.99  35.86  1.781x  0.014
noise.wav  -a 128  24  54.25  22.13  2.493x  0.216
noise.wav  -V 2  24  43.81  18.35  2.414x  0.098
```

## Change from the previous Blood port

A separate Linux run compared the [previous Blood build](https://github.com/phren0logy/velvet-mp3/tree/0e0715d6c9e5d0b8ef4ef37906917c3483edd8e8), Rust 0.1.1 and the updated port. It used the same inputs and thread counts, one warmup and all six execution orders per workload. The new Blood build was **1.191×** faster by single-thread cycles and **1.063×** faster by 24-thread elapsed time than the previous Blood build. These figures include both the algorithm and compiler changes. The previous build targeted different output bytes. Only the new Blood build was required to match Rust 0.1.1.

## Render again

Use [Bloodshot d38ad2d](https://github.com/anomalyco/bloodshot/tree/d38ad2d78d4d852b6efe1e6a5ff682a4772ab0db), which pins Blood 0.0.29. Copy `velvet_speed.blood` to `src/examples/flagship/` in that checkout, then run the following from its root.

```sh
./scripts/bloodshot setup
./scripts/bloodshot verify velvet_speed
./scripts/bloodshot render velvet_speed target/velvet-speed.mp4 --preset print --no-audio
./target/velvet_speed --still target/velvet-speed.png --at f480
```
