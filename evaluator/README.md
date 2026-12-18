English | [简体中文](./README_cn.md)

# Piper TTS evaluation

This document describes how the performance and accuracy figures of this repository are produced.

## Prerequisites

- Board: NX-3 (A1000) or NX-5 (C1200) with libbsnnrt 0.13.0 and PyBSNN.
- Model packages under `model/<chip>/` checked with `sh tools/verify.sh --chip <chip>`.

## NPU inference benchmark

2026-12-18 · libbsnnrt 0.13.0 · firmware master-v8.0.0 · automatic engine selection.

| Board | System | Kernel | bstnpu driver |
|---|---|---|---|
| Kalos (A1000) | 2.1.0_20261117-001338_371859 | 5.10.59+2.0.0-rt52 | 0.1.5 |
| Aura (C1200) | V2.1.1_20261210-224245_391612 | 6.1.64-rt17 | 0.2.3 |

One call returns 1,024 audio samples. The rate applies to this unit of work. Each package runs with random inputs and batch size 1. After one warm-up, a monotonic clock on the board measures only `bsnn_run` and `bsnn_wait`. Input copies, explicit memory synchronization and CPU pre- and post-processing are excluded. Each of three rounds averages N calls. The reported latency is the median of the three round means. The equivalent rate is 1000 divided by latency in milliseconds.

An independent two-call probe sets N to 50 below 15 ms, 20 from 15 to under 80 ms, 8 from 80 to under 300 ms, or 3 at 300 ms and above. Single-package rates use unrounded latency. Split estimates add the reported millisecond values. A separate stability test runs for at least five seconds and counts calls by completion status. Numbered links lead to the reports. Timing does not verify accuracy.

| Model | Packages | NX-3 A1000 (ms / equivalent calls/s) | NX-5 C1200 (ms / equivalent calls/s) |
|---|---:|---:|---:|
| `en_US-lessac-medium` | 1 | 5.461 / 183.13 ([1](../benchmarks/a1000/en_US-lessac-medium-a1000/tts.md)) | 4.533 / 220.60 ([1](../benchmarks/c1200/en_US-lessac-medium-c1200/tts.md)) |
| `zh_CN-chaowen-medium` | 1 | 5.463 / 183.04 ([1](../benchmarks/a1000/zh_CN-chaowen-medium-a1000/tts.md)) | 4.537 / 220.41 ([1](../benchmarks/c1200/zh_CN-chaowen-medium-c1200/tts.md)) |
| `zh_CN-huayan-medium` | 1 | 5.462 / 183.09 ([1](../benchmarks/a1000/zh_CN-huayan-medium-a1000/tts.md)) | 4.536 / 220.47 ([1](../benchmarks/c1200/zh_CN-huayan-medium-c1200/tts.md)) |
| `zh_CN-huayan-x_low` | 1 | 4.803 / 208.18 ([1](../benchmarks/a1000/zh_CN-huayan-x_low-a1000/tts.md)) | 4.064 / 246.07 ([1](../benchmarks/c1200/zh_CN-huayan-x_low-c1200/tts.md)) |
| `zh_CN-xiao_ya-medium` | 1 | 5.464 / 183.00 ([1](../benchmarks/a1000/zh_CN-xiao_ya-medium-a1000/tts.md)) | 4.537 / 220.40 ([1](../benchmarks/c1200/zh_CN-xiao_ya-medium-c1200/tts.md)) |

### Reproduce on the board

Install g++ with C++17 support and the libbsnnrt and libbsrpc development files on the board. Start Bash at the repository root and select the target platform.

```bash
CHIP=c1200  # Aura: c1200, Kalos: a1000
sh tools/bench/build.sh
sh tools/verify.sh --chip "$CHIP" en_US-lessac-medium
sh tools/benchmark.sh en_US-lessac-medium --chip "$CHIP"
```
