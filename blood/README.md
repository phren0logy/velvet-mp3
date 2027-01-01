# Velvet MP3 in Blood

This directory contains the native Blood CPU encoder, file readers, tags and CLI. It has no Rust build or runtime dependency. The reference is the portable Rust encoder from [Velvet MP3 0.1.1](https://github.com/marcoarment/velvet-mp3/tree/1a2540158c2d2c7e039c859658f0e05721dab3c2). See [Linux and Mac measurements](../benchmarks/bloodshot/platforms.md).

## Build and run

Install [Blood](https://github.com/anomalyco/blood) and Clang, then run these commands from the repository root.

```sh
blood toolchain install 0.0.30
cd blood
blood --version
blood build --opt 3 -o velvetmp3
./velvetmp3 -V 2 input.wav output.mp3
./velvetmp3 --help
```

Run Blood commands inside this directory so the compiler reads the version in [package.blood](package.blood). For an upgrade, install the new toolchain, change the pin, rebuild and repeat the checks below. Linux validation used Clang 22. If Blood flags a problem with your system Clang, select a supported one with `BLOOD_CC=clang-22`.

The CLI accepts WAV, AIFF and FLAC. Use `-b 128` for constant bitrate, `-a 128` for average bitrate or `-V 2` for constant quality. `-t` limits workers. For live output, pipe WAV through `./velvetmp3 --live - -`. Standard output keeps the initial streaming header. Regular files get the final seek and gapless information.

The CLI reads large regular WAV files in 65,536-frame blocks when the data chunk starts within the first 4 KiB. Other file inputs and non-WAV pipes are buffered in memory. WAV from stdin to stdout streams incrementally. The CLI omits the interactive progress bar and prints abbreviated statistics with `-v`. The existing C, Swift and browser interfaces still use Rust.

## Blood API

Use `velvet.encode(channels, rate, settings)` for a complete seekable file. Each channel is a `Vec<f32>` with full scale 1.0. The streaming API accepts planar samples through `push` and interleaved samples through `push_interleaved`. Both forms borrow the caller's data.

```blood
provide { std.tasks.PoolTasks } {
    let settings = velvet.Settings { mode: .Cbr(128), threads: 4 }
    let encoder = velvet.Encoder.new(44100, 2, settings)?
    let mp3: Vec<u8> = []
    for chunk in chunks {
        encoder.push_interleaved(chunk, mut mp3)?
    }
    let summary = encoder.finish(mut mp3)
    mp3.copy_from_slice(0, summary.header, 0, summary.header.len())
}
```

Each stereo chunk contains complete left/right pairs. You can drain the output vector after each push. For a seekable sink, overwrite the first MP3 frame at its original offset with `summary.header` after finishing. Account for any ID3 bytes you wrote first. Calling `finish` again returns the same summary, and subsequent input fails with `EncodeError.Finished`.

## Keeping parallel work byte-identical

The quantizer in [curve.blood](curve.blood) evaluates eight candidate steps at once for bands whose quantized values fit in one bit. Each SIMD lane follows the original summation order for one candidate. Compile-time tables convert the masks into Huffman costs. Changing the order of floating-point additions can change the winning step.

The 0.1.1 port reuses the best exponent when the search price is unchanged. For CBR and ABR it skips interpolated points when building the rate–distortion hull and restores points refined by treble lifting. ABR retries with a wider range when the predicted price misses, committing its running totals only once. The quantizer scores scalefactors before trimming pairs and defers the full Huffman search for long tails. The spectrum analysis shares log estimates between adjacent high-frequency bins while preserving the order of both prefix additions.

The bit reservoir links consecutive frames. [reservoir.blood](reservoir.blood) groups transitions that update overlapping ranges of reservoir states and reuses the cost buffers. [packing.blood](packing.blood) computes each frame's exact length and reservoir offset in order, runs the bit writers in parallel, then appends their output in frame order. Both serial and parallel writers check the actual lengths against the plan.

## Check correctness and speed

From this directory, run the following commands.

```sh
blood check
blood lint
blood test --release
blood test --release -k 'grouped reservoir' -k 'eight binary steps' --seeds 1000
cd ..
cargo build --release
python3 tools/check-blood.py
python3 tools/compare-blood.py --threads 1 8 --repeat 5
```

The Blood suite checks the seven complete-file hashes from [tests/same.rs](../tests/same.rs) with one and four workers. It also tests tie handling, streaming, resampling, the bit reservoir and separate floating-point rounding. The order of equal-cost price and scalefactor candidates affects later frames. Preserve it when changing the sort.

The check script runs the original CLI tests against Blood and compares 112 WAV encodes across input rates, channel counts, lengths and modes. Run `python3 tools/check-blood.py --extended` to add 81 comparisons of single-threaded Rust against eight Blood workers. These cover every CBR bitrate, seven ABR targets and six VBR quality settings on three 30-second clips.

The comparison script generates the same three 30-second clips as [tools/compare.py](../tools/compare.py). It alternates the programs, discards a warmup pair, checks every output byte across builds and thread counts, and reports median wall time including file I/O. A speedup above 1 means Blood was faster. Use `--clips a.wav b.flac` to supply local inputs or `--modes="-b 40,-b 48,-b 320"` to check additional rates. The script runs locally and needs only Python's standard library.

On a busy Linux machine with `perf` installed, pin both programs to one available CPU and count user-mode cycles. For example, to use CPU 4, run the following from the repository root.

```sh
nice -n 12 taskset -c 4 python3 tools/compare-blood.py --cycles --threads 1 --repeat 6
```

The last two columns show the median of the paired Rust/Blood ratios and their median absolute deviation (MAD). Larger deviations indicate more variation between runs. Cache and memory contention can still affect cycle counts. Use wall time to measure throughput with multiple workers.
