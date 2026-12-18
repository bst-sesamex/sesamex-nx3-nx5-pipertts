# Piper TTS · `zh_CN-huayan-x_low-a1000`

Text-to-speech (vocoder) · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `zh_CN-huayan-x_low`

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
| Latency (median) | **4.803 ms** (rounds: 4.803, 4.798, 4.814 ms, 50 inferences per round) |
| Equivalent rate | **208.18 FPS** |
| Probe latency | 4.817 ms |
| NPU memory | 6.9 MiB (weights 3.8 MiB, internal 3.1 MiB, I/O 0.0 MiB) |
| Stability | 1040 inferences in 5.00 s, 0 failures |
| Model UID | `0x1bba0078` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `z_p` | 1x96x1x4 | INT8 | DEFAULT | DWH |
| outputs | 1 tensor | | | |

## Package

Directory `model/a1000/zh_CN-huayan-x_low-a1000/`, compiled from [`conversion/configs/a1000/zh_CN-huayan-x_low-a1000/tts.yaml`](../../../conversion/configs/a1000/zh_CN-huayan-x_low-a1000/tts.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 3,961,920 | `b3c3f48eefe18f04d32abb3b5a3a00dc70e2135bbeb27249fc1e7156510d7d8a` |
| `zh_CN-huayan-x_low_flow_dec_4d.ModelGraph.bin` | 1,332 | `ec0e3de0f2ddd9468f25f5572404e89e280622aa14b63dfac64e0ce0164f75c1` |
| `zh_CN-huayan-x_low_flow_dec_4d.ModelGraph.bin.txt` | 23,546 | `ae148e522cbcbf20027f37272b939d20f350f61431c3243ac56901582158494f` |
| `zh_CN-huayan-x_low_flow_dec_4d.meta` | 1,571 | `568b039d66afa681fc7726025e2b6e083750d4fd3e59bb649d95c8670407f5b3` |
| `zh_CN-huayan-x_low_flow_dec_4d.sdag.bin` | 191,232 | `b67a5fcdd7f5faf7a3c790dd404f2bd4711192f221dfe746be6f9fd031bf6a63` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 zh_CN-huayan-x_low
sh tools/benchmark.sh zh_CN-huayan-x_low --chip a1000
```
