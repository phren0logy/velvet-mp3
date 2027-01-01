# Velvet MP3 speed comparison

[Compare the M2 Max MacBook Pro and Intel Linux results](platforms.md) for all nine workloads. The original film below shows the Linux run.

The reference is the Rust CPU encoder at [94bcb2e](https://github.com/marcoarment/velvet-mp3/commit/94bcb2e261e10236eab10860f228e99c382c0f43), built with `cargo build --release`. The [Blood 0.0.29 build](../../blood/README.md#build-and-run) used Clang 22. These results predate the upstream 0.1.1 changes to speed and output.

[Play the 12-second film](velvet-speed.mp4) or [open the full-size chart](velvet-speed.png). The [Bloodshot source](velvet_speed.blood) contains the benchmark snapshot and waveform, so rendering requires no audio files.

The opening race illustrates one workload, the synthetic voice clip at 128 kbps ABR with 24 threads. Each playhead moves at a constant rate over the measured median time, slowed down 60×. The waveform shows RMS amplitude in 1/6-second windows. The animation is silent.

The chart shows the median of six paired Rust/Blood ratios per workload. This is why the 2.637× voice result differs slightly from dividing the two median times in the opening shot. The headline values are medians across the nine workloads. All encodes were checked byte for byte. The shared machine's other work can affect elapsed time.

## Measurements

The [local benchmark](../../tools/compare-blood.py) alternated execution order after a warmup. The following commands reproduce the two configurations on Linux with perf and CPU 4 available. MAD is the median absolute deviation of the paired ratios.

```sh
nice -n 15 taskset -c 4 python3 tools/compare-blood.py --cycles --threads 1 --repeat 6
nice -n 15 python3 tools/compare-blood.py --threads 24 --repeat 6
```

```text
clip  mode  threads  Rust_Mcycles  Blood_Mcycles  paired_speedup  MAD
music.wav  -b 128  1  1798.32  1267.06  1.420x  0.007
music.wav  -a 128  1  1597.23  1032.96  1.545x  0.014
music.wav  -V 2  1  1059.97  759.40  1.394x  0.003
voice.wav  -b 128  1  1273.65  810.51  1.569x  0.006
voice.wav  -a 128  1  1164.37  673.65  1.730x  0.003
voice.wav  -V 2  1  710.82  465.69  1.528x  0.003
noise.wav  -b 128  1  1924.11  1334.06  1.440x  0.008
noise.wav  -a 128  1  2106.25  1295.33  1.625x  0.003
noise.wav  -V 2  1  1160.84  848.75  1.366x  0.002

clip  mode  threads  Rust_ms  Blood_ms  paired_speedup  MAD
music.wav  -b 128  24  69.97  41.11  1.697x  0.003
music.wav  -a 128  24  56.19  25.78  2.171x  0.112
music.wav  -V 2  24  45.68  21.27  2.111x  0.015
voice.wav  -b 128  24  61.72  32.45  1.900x  0.036
voice.wav  -a 128  24  49.22  18.44  2.637x  0.099
voice.wav  -V 2  24  37.37  15.08  2.529x  0.080
noise.wav  -b 128  24  68.47  38.34  1.761x  0.053
noise.wav  -a 128  24  65.71  26.85  2.416x  0.049
noise.wav  -V 2  24  44.40  19.51  2.246x  0.059
```

## Render again

Use [Bloodshot d38ad2d](https://github.com/anomalyco/bloodshot/tree/d38ad2d78d4d852b6efe1e6a5ff682a4772ab0db), which pins Blood 0.0.29. Copy `velvet_speed.blood` to `src/examples/flagship/` in that checkout, then run the following from its root.

```sh
./scripts/bloodshot setup
./scripts/bloodshot verify velvet_speed
./scripts/bloodshot render velvet_speed target/velvet-speed.mp4 --preset print --no-audio
./target/velvet_speed --still target/velvet-speed.png --at f480
```
