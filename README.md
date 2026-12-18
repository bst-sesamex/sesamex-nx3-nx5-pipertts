English | [简体中文](./README_cn.md)

# Piper TTS

Target platforms are NX-3 (Kalos board, A1000 chip) and NX-5 (Aura board, C1200 chip).

Neural text-to-speech with Piper: the `flow + dec` (HiFi-GAN) vocoder subgraph for five voices. The models are compiled with BSTNNX 8.3.1 for Black Sesame NX-3 (A1000) and NX-5 (C1200); this repository provides the compiled packages, Python and C++ samples, conversion configs and test reports.

## Overview

- **Task**: Text-to-speech (vocoder)
- **Upstream**: [rhasspy/piper](https://github.com/rhasspy/piper)
- **Toolchain**: BSTNNX 8.3.1 (`8.3.1-de1720ad`)
- **Board runtime**: libbsnnrt 0.13.0
Training code is not part of this repository.

### Deployment notes

- Input: latent `z_p` (`[1,192,1,4]`, or `[1,96,1,4]` for `zh_CN-huayan-x_low`). Output: 1024 audio samples per call.
- `conversion/prepare_piper_4d.py` rewrites the voice ONNX into a 4D graph; the text front end and the duration / encoder parts of Piper run on the host and are not included.
- `test_data/` contains sample `z_p` inputs (`.npy`).

### Upstream pretrained weights

- Official Piper voice ONNX checkpoints (`en_US-lessac-medium`, `zh_CN-huayan-x_low`, `zh_CN-huayan-medium`, `zh_CN-chaowen-medium`, `zh_CN-xiao_ya-medium`): https://huggingface.co/rhasspy/piper-voices (upstream: https://github.com/rhasspy/piper)

## Supported models

| Model | Task | Input | Parts | NX-3 (A1000) equivalent calls/s | NX-5 (C1200) equivalent calls/s |
|-|-|-|-:|-:|-:|
| `en_US-lessac-medium` | Text-to-speech (vocoder) | 1x192x1x4 | 1 | [183.13](benchmarks/a1000/en_US-lessac-medium-a1000/tts.md) | [220.60](benchmarks/c1200/en_US-lessac-medium-c1200/tts.md) |
| `zh_CN-chaowen-medium` | Text-to-speech (vocoder) | 1x192x1x4 | 1 | [183.04](benchmarks/a1000/zh_CN-chaowen-medium-a1000/tts.md) | [220.41](benchmarks/c1200/zh_CN-chaowen-medium-c1200/tts.md) |
| `zh_CN-huayan-medium` | Text-to-speech (vocoder) | 1x192x1x4 | 1 | [183.09](benchmarks/a1000/zh_CN-huayan-medium-a1000/tts.md) | [220.47](benchmarks/c1200/zh_CN-huayan-medium-c1200/tts.md) |
| `zh_CN-huayan-x_low` | Text-to-speech (vocoder) | 1x96x1x4 | 1 | [208.18](benchmarks/a1000/zh_CN-huayan-x_low-a1000/tts.md) | [246.07](benchmarks/c1200/zh_CN-huayan-x_low-c1200/tts.md) |
| `zh_CN-xiao_ya-medium` | Text-to-speech (vocoder) | 1x192x1x4 | 1 | [183.00](benchmarks/a1000/zh_CN-xiao_ya-medium-a1000/tts.md) | [220.40](benchmarks/c1200/zh_CN-xiao_ya-medium-c1200/tts.md) |

Each call produces 1,024 samples. The rate counts calls per second.

Each package runs with random inputs and batch size 1. After one warm-up, a monotonic clock on the board measures only `bsnn_run` and `bsnn_wait`. Input copies, explicit memory synchronization and CPU pre- and post-processing are excluded. Each of three rounds averages N calls. The reported latency is the median of the three round means. The equivalent rate is 1000 divided by latency in milliseconds. Single-package rates use the unrounded latency. Split-model sums use the displayed millisecond values. Stability is measured separately. [Method](./evaluator/README.md)

## Model packages

| Chip | Model | Package directories (execution order) | Size | Config | Report |
|-|-|-|-:|-|-|
| A1000 | `en_US-lessac-medium` | `en_US-lessac-medium-a1000` | 9.4 MiB | [1](conversion/configs/a1000/en_US-lessac-medium-a1000/tts.yaml) | [1](benchmarks/a1000/en_US-lessac-medium-a1000/tts.md) |
| C1200 | `en_US-lessac-medium` | `en_US-lessac-medium-c1200` | 9.5 MiB | [1](conversion/configs/c1200/en_US-lessac-medium-c1200/tts.yaml) | [1](benchmarks/c1200/en_US-lessac-medium-c1200/tts.md) |
| A1000 | `zh_CN-chaowen-medium` | `zh_CN-chaowen-medium-a1000` | 9.4 MiB | [1](conversion/configs/a1000/zh_CN-chaowen-medium-a1000/tts.yaml) | [1](benchmarks/a1000/zh_CN-chaowen-medium-a1000/tts.md) |
| C1200 | `zh_CN-chaowen-medium` | `zh_CN-chaowen-medium-c1200` | 9.5 MiB | [1](conversion/configs/c1200/zh_CN-chaowen-medium-c1200/tts.yaml) | [1](benchmarks/c1200/zh_CN-chaowen-medium-c1200/tts.md) |
| A1000 | `zh_CN-huayan-medium` | `zh_CN-huayan-medium-a1000` | 9.4 MiB | [1](conversion/configs/a1000/zh_CN-huayan-medium-a1000/tts.yaml) | [1](benchmarks/a1000/zh_CN-huayan-medium-a1000/tts.md) |
| C1200 | `zh_CN-huayan-medium` | `zh_CN-huayan-medium-c1200` | 9.5 MiB | [1](conversion/configs/c1200/zh_CN-huayan-medium-c1200/tts.yaml) | [1](benchmarks/c1200/zh_CN-huayan-medium-c1200/tts.md) |
| A1000 | `zh_CN-huayan-x_low` | `zh_CN-huayan-x_low-a1000` | 4.0 MiB | [1](conversion/configs/a1000/zh_CN-huayan-x_low-a1000/tts.yaml) | [1](benchmarks/a1000/zh_CN-huayan-x_low-a1000/tts.md) |
| C1200 | `zh_CN-huayan-x_low` | `zh_CN-huayan-x_low-c1200` | 4.0 MiB | [1](conversion/configs/c1200/zh_CN-huayan-x_low-c1200/tts.yaml) | [1](benchmarks/c1200/zh_CN-huayan-x_low-c1200/tts.md) |
| A1000 | `zh_CN-xiao_ya-medium` | `zh_CN-xiao_ya-medium-a1000` | 9.4 MiB | [1](conversion/configs/a1000/zh_CN-xiao_ya-medium-a1000/tts.yaml) | [1](benchmarks/a1000/zh_CN-xiao_ya-medium-a1000/tts.md) |
| C1200 | `zh_CN-xiao_ya-medium` | `zh_CN-xiao_ya-medium-c1200` | 9.5 MiB | [1](conversion/configs/c1200/zh_CN-xiao_ya-medium-c1200/tts.yaml) | [1](benchmarks/c1200/zh_CN-xiao_ya-medium-c1200/tts.md) |

The model packages are stored in this repository under `model/<chip>/<package>/` and can be used on the board right after cloning. Run `sh tools/verify.sh --chip <chip> <model>` to check every file against the SHA256 in `manifest.yaml`.

## Layout

```text
.
├── README.md / README_cn.md
├── LICENSE                                # MIT
├── manifest.yaml                          # model index and per-file SHA256
├── model/<chip>/<package>/                # compiled model packages
├── conversion/                            # export scripts and compile configs
├── benchmarks/<chip>/<package>/<task>.md  # per-package test report
├── runtime/{common,cpp,python}/           # Python and C++ samples, shared headers
├── evaluator/                             # benchmark and accuracy instructions
├── test_data/                             # sample inputs and reference outputs
├── tools/                                 # zoo.py, verify / run / benchmark scripts, bsnn_bench
```

## Quick start

Requirements on the board: libbsnnrt 0.13.0 with PyBSNN, Python 3 with numpy, opencv-python and PyYAML, and g++ / CMake for the C++ sample.

Check the board installation with `python3 -c "import pybsnn"`. To install PyBSNN, obtain a wheel matching the board image, Python ABI and libbsnnrt from the corresponding SDK release. Copy it to the board. The repository does not include a wheel.

```bash
read -r -p "PyBSNN wheel path: " PYBSNN_WHEEL
sh tools/install_pybsnn.sh "$PYBSNN_WHEEL"
```

```bash
# On the board, from the repository root (use --chip a1000 on NX-3)
python3 tools/zoo.py list
sh tools/verify.sh --chip c1200 en_US-lessac-medium
sh tools/run.sh en_US-lessac-medium --chip c1200
sh tools/benchmark.sh en_US-lessac-medium --chip c1200

# Python sample (PyBSNN)
(cd runtime/python && python3 pybsnn_demo.py)

# C++ sample (native build on the board)
sh tools/build.sh
(cd runtime/cpp && bash run_demo.sh)
```

To compile the models yourself, see [conversion/README.md](./conversion/README.md).

## License

The code and documentation in this repository are licensed under the MIT License, see [LICENSE](./LICENSE).

The models are derived from the third-party projects and datasets below. Use and redistribution of the compiled models must also follow their licenses:

| Component | Source | License |
|-|-|-|
| Model code | [rhasspy/piper](https://github.com/rhasspy/piper) | MIT |
| Voice en_US-lessac-medium | [Blizzard 2013 Lessac dataset](https://www.cstr.ed.ac.uk/projects/blizzard/2013/lessac_blizzard2013/) | See dataset license |
| Voice zh_CN-chaowen-medium | [OHF-Voice/voice-datasets](https://github.com/OHF-Voice/voice-datasets) | CC0 |
| Voices zh_CN-huayan-* | [PlayVoice/HuaYan_TTS](https://github.com/PlayVoice/HuaYan_TTS) | Not stated in the model card |
| Voice zh_CN-xiao_ya-medium | BZNSYP (DataBaker) | Non-commercial |
