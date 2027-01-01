#!/usr/bin/env python3
"""Run the original CLI tests against Blood and compare deterministic WAV encodes."""
import argparse
import array
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent.parent
RUST = ROOT / "target/release/velvetmp3"
BLOOD = ROOT / "blood/velvetmp3"
RATES = [8000, 11025, 12000, 16000, 22050, 24000, 32000, 44100, 48000, 64000, 88200, 96000, 176400, 192000]
BITRATES = [32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
LENGTHS = [0, 1, 479, 575, 576, 577, 1151, 1152, 1153, 11025, 44100, 115200, 249341, 264960]


def cli_tests(folder):
    version = subprocess.check_output([RUST, "--version"], text=True).strip().split()[-1]
    env = dict(os.environ, CARGO_PKG_VERSION=version, CARGO_BIN_EXE_velvetmp3=str(BLOOD))
    test = folder / "cli"
    subprocess.run(["rustc", "--edition=2021", "--test", ROOT / "tests/cli.rs", "-o", test], env=env, check=True)
    subprocess.run([test], check=True)


def signal(rng, channels, length, silent):
    if silent:
        return bytes(2 * channels * length)
    pcm = array.array("h")
    for j in range(length):
        left = rng.randint(-32768, 32767)
        right = rng.randint(-32768, 32767)
        pcm.append(left)
        if channels == 2:
            # Alternate identical channels, independent noise and quiet sides.
            pcm.append((left, right, left // 2, 0)[j // 5300 % 4])
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm.tobytes()


def compare(folder, source, flags, threads, label):
    outputs = []
    for program, workers in [(RUST, 1), (BLOOD, threads)]:
        path = folder / f"out{len(outputs)}.mp3"
        subprocess.run([program, "-q", "-t", str(workers), *flags, source, path], check=True)
        outputs.append(path.read_bytes())
    a, b = outputs
    if a != b:
        offset = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        raise SystemExit(f"{label}, {flags}, {threads} workers differs at byte {offset}")


def check(folder):
    rng = random.Random(456)
    source = folder / "input.wav"
    for i in range(len(LENGTHS) * 8):
        rate = RATES[i % len(RATES)]
        channels = i // 7 % 2 + 1
        length = LENGTHS[i // 8]
        with wave.open(str(source), "wb") as wav:
            wav.setparams((channels, 2, rate, 0, "NONE", ""))
            wav.writeframes(signal(rng, channels, length, i % 7 == 0))
        flags = [["-b", str(BITRATES[i % len(BITRATES)])],
                 ["-a", str(32 + i * 13 % 289)],
                 ["-V", str((i * 21 % 100) / 10)]][i % 3]
        if i % 5 == 0:
            flags += ["-r", str([32000, 44100, 48000][i // 5 % 3])]
        if i % 4 == 0:
            flags.append("--live")
        compare(folder, source, flags, (1, 4, 8)[i % 3], f"Case {i}, {rate} Hz, {channels} ch, {length} samples")
    print(f"{len(LENGTHS) * 8} WAV encodes matched byte for byte")


def extended(folder):
    sys.dont_write_bytecode = True
    from compare import generate

    modes = [("-b", BITRATES), ("-a", [32, 48, 72, 95, 128, 199, 320]), ("-V", [0, 0.1, 2, 5, 8, 9.999])]
    for source in generate(folder):
        for flag, values in modes:
            for value in values:
                compare(folder, source, [flag, str(value)], 8, source.name)
        print(f"{source.name} matched byte for byte across all {sum(len(v) for _, v in modes)} settings")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extended", action="store_true", help="also sweep bitrates and quality on 30-second clips")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="velvet-check-") as tmp:
        cli_tests(Path(tmp))
        check(Path(tmp))
        if args.extended:
            extended(Path(tmp))
