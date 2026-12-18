# Piper TTS · `en_US-lessac-medium-a1000`

Text-to-speech (vocoder) · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `en_US-lessac-medium`

## Test environment

| Item | Value |
|---|---|
| Board | Kalos · NX-3 (A1000) |
| System | BST OS `2.1.0_20261117-001338_371859`, kernel `5.10.59+2.0.0-rt52` |
| Runtime | libbsnnrt `0.13.0`, bstnpu `0.1.5`, firmware `master-v8.0.0`, auto engine |
| Tool | `tools/bench/bsnn_bench` (native C++17 build) |
| Method | Random input, batch 1. One untimed warm-up. Each of three rounds averages N synchronous `bsnn_run` + `bsnn_wait` calls. Report the median of the round means. Exclude input copies, explicit memory synchronization, CPU preprocessing and postprocessing. |
| Round length | A separate probe selects 50, 20, 8 or 3 calls per round at thresholds of 15, 80 and 300 ms. |
| Stability | Separate back-to-back run for at least 5 seconds after timing. |
| Date | 2026-12-18 |

## Results

| Item | Value |
|---|---|
| Timing status | Completed |
| Latency (median) | **5.461 ms** (rounds: 5.462, 5.461, 5.457 ms, 50 inferences per round) |
| Equivalent rate | **183.13 FPS** |
| Probe latency | 5.470 ms |
| NPU memory | 12.3 MiB (weights 9.2 MiB, internal 3.1 MiB, I/O 0.0 MiB) |
| Stability | 914 inferences in 5.00 s, 0 failures |
| Model UID | `0xfb0e44e1` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `z_p` | 1x192x1x4 | INT8 | DEFAULT | DWH |
| outputs | 1 tensor | | | |

## Package

Directory `model/a1000/en_US-lessac-medium-a1000/`, compiled from [`conversion/configs/a1000/en_US-lessac-medium-a1000/tts.yaml`](../../../conversion/configs/a1000/en_US-lessac-medium-a1000/tts.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `en_US-lessac-medium_flow_dec_4d.ModelGraph.bin` | 1,332 | `ec0e3de0f2ddd9468f25f5572404e89e280622aa14b63dfac64e0ce0164f75c1` |
| `en_US-lessac-medium_flow_dec_4d.ModelGraph.bin.txt` | 23,546 | `ae148e522cbcbf20027f37272b939d20f350f61431c3243ac56901582158494f` |
| `en_US-lessac-medium_flow_dec_4d.meta` | 1,576 | `b0e7bd9fccbc09f88f09f36460e784158cb42d2e9206c94f5a1b4b4819e03ccc` |
| `en_US-lessac-medium_flow_dec_4d.sdag.bin` | 191,232 | `16f81e2204876241ac23c48b4afa47e14a616e8a416eb9f90e45327fe511095a` |
| `weights.bin` | 9,660,224 | `90187798a73afe9417b7631ef123bb89ed8365e12a0fd07e38d8b943d7c3b20f` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 en_US-lessac-medium
sh tools/benchmark.sh en_US-lessac-medium --chip a1000
```
