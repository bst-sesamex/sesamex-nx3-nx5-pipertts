# Piper TTS · `zh_CN-xiao_ya-medium-a1000`

Text-to-speech (vocoder) · NX-3 (A1000) · BSTNNX `8.3.1-de1720ad` · model `zh_CN-xiao_ya-medium`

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
| Latency (median) | **5.464 ms** (rounds: 5.463, 5.464, 5.464 ms, 50 inferences per round) |
| Equivalent rate | **183.00 FPS** |
| Probe latency | 5.479 ms |
| NPU memory | 12.3 MiB (weights 9.2 MiB, internal 3.1 MiB, I/O 0.0 MiB) |
| Stability | 914 inferences in 5.00 s, 0 failures |
| Model UID | `0x63897224` |

Equivalent FPS uses the unrounded package latency. A split-model estimate sums the displayed per-package latencies once each, excluding inter-stage work and repeated calls. Stability counts use a separate wall-clock interval. This timing test does not validate output accuracy.

## Inputs and outputs

| Tensor | Shape | Type | Format | Layout |
|-|-|-|-|-|
| input `z_p` | 1x192x1x4 | INT8 | DEFAULT | DWH |
| outputs | 1 tensor | | | |

## Package

Directory `model/a1000/zh_CN-xiao_ya-medium-a1000/`, compiled from [`conversion/configs/a1000/zh_CN-xiao_ya-medium-a1000/tts.yaml`](../../../conversion/configs/a1000/zh_CN-xiao_ya-medium-a1000/tts.yaml).

| File | Size (bytes) | SHA256 |
|-|-:|-|
| `weights.bin` | 9,660,224 | `442dc62b30fdbcb4ca40988ad08109f2f25caae547dbfc415dffda511ae96cd2` |
| `zh_CN-xiao_ya-medium.ModelGraph.bin` | 1,332 | `ec0e3de0f2ddd9468f25f5572404e89e280622aa14b63dfac64e0ce0164f75c1` |
| `zh_CN-xiao_ya-medium.ModelGraph.bin.txt` | 23,546 | `ae148e522cbcbf20027f37272b939d20f350f61431c3243ac56901582158494f` |
| `zh_CN-xiao_ya-medium.meta` | 1,564 | `6f889dad3459d9059211b474aa9921e87166749b02ba94940abb748df2cfc1f1` |
| `zh_CN-xiao_ya-medium.sdag.bin` | 191,232 | `645df4c61fc8c66aea5b50b2dafdd5ba787e98126596d975b01260596b5cc5df` |

## Reproduce

On the board, from the repository root:

```bash
sh tools/verify.sh --chip a1000 zh_CN-xiao_ya-medium
sh tools/benchmark.sh zh_CN-xiao_ya-medium --chip a1000
```
