#!/usr/bin/env python3
"""Compare complete Rust and Blood encodes on this machine, including file I/O."""
import argparse
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
from compare import ROOT, generate


def measure(program, source, output, mode, threads, cycles):
    command = [program, "-q", "-t", str(threads), *mode.split(), source, output]
    if cycles:
        # Hybrid Intel CPUs report separate core and atom events. Only the
        # event for the pinned CPU should have a count.
        result = subprocess.run(["perf", "stat", "-x,", "-e", "cycles:u", "--", *command],
                                stderr=subprocess.PIPE, text=True, check=True)
        counts = []
        for line in result.stderr.splitlines():
            fields = line.split(",")
            if len(fields) >= 3 and "cycles" in fields[2] and fields[0].isdigit():
                counts.append(int(fields[0]))
        if len(counts) != 1 or not counts[0]:
            raise SystemExit(f"Expected one CPU cycle count from perf, got {result.stderr}")
        return counts[0] / 1e6
    start = time.perf_counter_ns()
    subprocess.run(command, check=True)
    return (time.perf_counter_ns() - start) / 1e6


def compare(args, folder):
    programs = (args.rust.resolve(), args.blood.resolve())
    for program in programs:
        if not program.is_file():
            raise SystemExit(f"Build {program} first")
    clips = args.clips or generate(folder)
    outputs = (folder / "rust.mp3", folder / "blood.mp3")
    unit = "Mcycles" if args.cycles else "ms"
    print(f"clip  mode  threads  Rust_{unit}  Blood_{unit}  paired_speedup  MAD")
    for clip in clips:
        for mode in args.modes.split(","):
            reference = None
            for threads in args.threads:
                runs = ([], [])
                for iteration in range(args.repeat + 1):
                    for i in ((0, 1) if iteration % 2 == 0 else (1, 0)):
                        ms = measure(programs[i], clip, outputs[i], mode, threads, args.cycles)
                        if iteration:
                            runs[i].append(ms)
                        data = outputs[i].read_bytes()
                        if reference is None:
                            reference = data
                        if data != reference:
                            offset = next((k for k, (a, b) in enumerate(zip(data, reference)) if a != b),
                                          min(len(data), len(reference)))
                            raise SystemExit(f"{programs[i]} {clip} {mode} -t {threads} differs at byte {offset}")
                rust, blood = map(statistics.median, runs)
                ratios = [a / b for a, b in zip(*runs)]
                speedup = statistics.median(ratios)
                mad = statistics.median(abs(x - speedup) for x in ratios)
                print(f"{clip.name}  {mode}  {threads}  {rust:.2f}  {blood:.2f}  "
                      f"{speedup:.3f}x  {mad:.3f}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rust", type=Path, default=ROOT / "target/release/velvetmp3")
    parser.add_argument("--blood", type=Path, default=ROOT / "blood/velvetmp3")
    parser.add_argument("--modes", default="-b 128,-a 128,-V 2")
    parser.add_argument("--threads", type=int, nargs="+", default=sorted({1, os.cpu_count() or 1}))
    parser.add_argument("--cycles", action="store_true", help="Linux perf user cycles on one pinned CPU")
    parser.add_argument("--repeat", type=int, default=5, help="timed pairs after warmup")
    parser.add_argument("--clips", type=Path, nargs="+", help="local inputs in place of generated WAVs")
    options = parser.parse_args()
    if options.repeat < 1 or min(options.threads) < 1:
        parser.error("repeat and thread counts must be positive")
    if options.cycles and (options.threads != [1] or not hasattr(os, "sched_getaffinity")
                           or len(os.sched_getaffinity(0)) != 1):
        parser.error("use taskset to pin the benchmark to a single CPU and pass --threads 1 with --cycles")
    with tempfile.TemporaryDirectory(prefix="velvet-blood-") as tmp:
        compare(options, Path(tmp))
