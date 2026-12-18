# Piper TTS · `en_US-lessac-medium-c1200`

Text-to-speech (vocoder) · NX-5 (C1200) · BSTNNX `8.3.1-de1720ad` · model `en_US-lessac-medium`

## Test environment

| Item | Value |
|---|---|
| Board | Aura · NX-5 (C1200) |
| System | BST OS `V2.1.1_20261210-224245_391612`, kernel `6.1.64-rt17` |
| Runtime | libbsnnrt `0.13.0`, bstnpu `0.2.3`, firmware `master-v8.0.0`, auto engine |
| Tool | `tools/bench/bsnn_bench` (native C++17 build) |
| Method | Random input, batch 1. One untimed warm-up. Each of three rounds averages N synchronous `bsnn_run` + `bsnn_wait` calls. Report the median of the round means. Exclude input copies, explicit memory synchronization, CPU preprocessing and postprocessing. |
| Round length | A separate probe selects 50, 20, 8 or 3 calls per round at thresholds of 15, 80 and 300 ms. |
| Stability | Separate back-to-back run for at least 5 seconds after timing. |
| Date | 2026-12-18 |

## Results

| Item | Value |
|---|---|
| Timing status | Completed |
| Latency (median) | **4.533 ms** (rounds: 4.533, 4.541, 4.530 ms, 50 inferences per round) |
| Equivalent rate | **220.60 FPS** |
| Probe latency | 4.529 ms |
| NPU memory | 12.7 MiB (weights 9.3 MiB, internal 3.4 MiB, I/O 0.0 MiB) |
| Stability | 1099 inferences in 5.00 s, 0 failures |
| Model UID | `0x3973e04b` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `z_p` | 1x192x1x4 | INT8 | DEFAULT | DWH |
| outputs | 1 tensor | | | |

## Package

Directory `model/c1200/en_US-lessac-medium-c1200/`, compiled from [`conversion/configs/c1200/en_US-lessac-medium-c1200/tts.yaml`](../../../conversion/configs/c1200/en_US-lessac-medium-c1200/tts.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `en_US-lessac-medium.ModelGraph.bin` | 1,492 | `410ee4b216282d476227b8e21471efcedf5b04738bd43e573647bc266de8472c` |
| `en_US-lessac-medium.ModelGraph.bin.txt` | 26,454 | `7e3ee3d7d0ed2fa45ef7fdfa16b565ab87e34da2ca39f9457f16839ac65d5396` |
| `en_US-lessac-medium.meta` | 1,561 | `35481d0532e1ae87f5fccdcafb4dde2eeee5e7a2baa294261e968eb43d271cf9` |
| `en_US-lessac-medium.sdag.bin` | 202,240 | `97a2f6d7fa796b1e8f2cc505d3f0093cd84b375300fde3087f708573daef54e7` |
| `weights.bin` | 9,702,592 | `27855f190824c759e51c06ccabb08e6d45c52d5c84ca846b2beeb03820738d85` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip c1200 en_US-lessac-medium
sh tools/benchmark.sh en_US-lessac-medium --chip c1200
```
