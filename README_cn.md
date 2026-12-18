[English](./README.md) | 简体中文

# Piper TTS

适用平台为 NX-3（Kalos 开发板，A1000 芯片）和 NX-5（Aura 开发板，C1200 芯片）。

Piper 神经网络语音合成：5 个音色的 `flow + dec`（HiFi-GAN）声码器子图。模型由 BSTNNX 8.3.1 为黑芝麻 NX-3（A1000）与 NX-5（C1200）编译；本仓库提供编译后的模型包、Python 与 C++ 示例、转换配置和测试报告。

## 概述

- **任务**：语音合成（声码器）
- **上游实现**：[rhasspy/piper](https://github.com/rhasspy/piper)
- **工具链**：BSTNNX 8.3.1 (`8.3.1-de1720ad`)
- **板端运行时**：libbsnnrt 0.13.0
训练代码不包含在本仓库中。

### 部署说明

- 输入：潜变量 `z_p`（`[1,192,1,4]`；`zh_CN-huayan-x_low` 为 `[1,96,1,4]`），每次调用输出 1024 个音频采样点。
- `conversion/prepare_piper_4d.py` 将音色 ONNX 改写为 4D 图；Piper 的文本前端与时长、编码器部分在主机侧运行，不包含在本仓库中。
- `test_data/` 提供示例 `z_p` 输入（`.npy`）。

### 上游预训练权重下载

- 官方 Piper 音色 ONNX 权重（`en_US-lessac-medium`、`zh_CN-huayan-x_low`、`zh_CN-huayan-medium`、`zh_CN-chaowen-medium`、`zh_CN-xiao_ya-medium`）：https://huggingface.co/rhasspy/piper-voices （上游：https://github.com/rhasspy/piper ）

## 支持的模型

| 模型 | 任务 | 输入 | 段数 | NX-3（A1000）折算次/秒 | NX-5（C1200）折算次/秒 |
|-|-|-|-:|-:|-:|
| `en_US-lessac-medium` | 语音合成（声码器） | 1x192x1x4 | 1 | [183.13](benchmarks/a1000/en_US-lessac-medium-a1000/tts.md) | [220.60](benchmarks/c1200/en_US-lessac-medium-c1200/tts.md) |
| `zh_CN-chaowen-medium` | 语音合成（声码器） | 1x192x1x4 | 1 | [183.04](benchmarks/a1000/zh_CN-chaowen-medium-a1000/tts.md) | [220.41](benchmarks/c1200/zh_CN-chaowen-medium-c1200/tts.md) |
| `zh_CN-huayan-medium` | 语音合成（声码器） | 1x192x1x4 | 1 | [183.09](benchmarks/a1000/zh_CN-huayan-medium-a1000/tts.md) | [220.47](benchmarks/c1200/zh_CN-huayan-medium-c1200/tts.md) |
| `zh_CN-huayan-x_low` | 语音合成（声码器） | 1x96x1x4 | 1 | [208.18](benchmarks/a1000/zh_CN-huayan-x_low-a1000/tts.md) | [246.07](benchmarks/c1200/zh_CN-huayan-x_low-c1200/tts.md) |
| `zh_CN-xiao_ya-medium` | 语音合成（声码器） | 1x192x1x4 | 1 | [183.00](benchmarks/a1000/zh_CN-xiao_ya-medium-a1000/tts.md) | [220.40](benchmarks/c1200/zh_CN-xiao_ya-medium-c1200/tts.md) |

每次输出 1024 个采样点，表中速率按调用次数计算。

每个模型包使用随机输入，batch 为 1。首次预热后，在板端用单调时钟仅测量 `bsnn_run` 和 `bsnn_wait`，不计输入复制、显式内存同步及 CPU 前后处理。每轮执行 N 次并计算平均时延，取 3 轮平均时延的中位数。每秒折算次数为 1000 除以时延（毫秒）。单包速率采用工具未舍入的时延换算，分段合计采用报告中各段的毫秒值。稳定性测试独立计数。 [测试方法](./evaluator/README_cn.md)

## 模型包

| 芯片 | 模型 | 包目录（按执行顺序） | 大小 | 编译配置 | 测试报告 |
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

模型包在本仓库 `model/<芯片>/<包目录>/` 下，克隆后可直接在板端使用。执行 `sh tools/verify.sh --chip <芯片> <模型>` 按 `manifest.yaml` 校验每个文件的 SHA256。

## 目录结构

```text
.
├── README.md / README_cn.md
├── LICENSE                                # MIT 许可
├── manifest.yaml                          # 模型索引与逐文件 SHA256
├── model/<chip>/<package>/                # 编译后的模型包
├── conversion/                            # 导出脚本与编译配置
├── benchmarks/<chip>/<package>/<task>.md  # 逐包测试报告
├── runtime/{common,cpp,python}/           # Python 与 C++ 示例、公共头文件
├── evaluator/                             # 性能与精度评测说明
├── test_data/                             # 示例输入与参考输出
├── tools/                                 # zoo.py、校验 / 运行 / 测速脚本、bsnn_bench
```

## 快速开始

板端需要：libbsnnrt 0.13.0 与 PyBSNN，Python 3 及 numpy、opencv-python、PyYAML，C++ 示例需要 g++ / CMake。

在板端执行 `python3 -c "import pybsnn"` 检查依赖。若未安装，请从目标板系统镜像配套的 SDK 发布包获取匹配 Python ABI 和 libbsnnrt 的 wheel，复制到板端后执行以下命令。仓库不含 wheel。

```bash
read -r -p "PyBSNN wheel path: " PYBSNN_WHEEL
sh tools/install_pybsnn.sh "$PYBSNN_WHEEL"
```

```bash
# 板端，在仓库根目录执行（在 A1000 平台上使用 --chip a1000）
python3 tools/zoo.py list
sh tools/verify.sh --chip c1200 en_US-lessac-medium
sh tools/run.sh en_US-lessac-medium --chip c1200
sh tools/benchmark.sh en_US-lessac-medium --chip c1200

# Python 示例（PyBSNN）
(cd runtime/python && python3 pybsnn_demo.py)

# C++ 示例（板端原生编译）
sh tools/build.sh
(cd runtime/cpp && bash run_demo.sh)
```

自行转换与编译模型见 [conversion/README_cn.md](./conversion/README_cn.md)。

## 许可

本仓库的代码与文档采用 MIT 许可，见 [LICENSE](./LICENSE)。

模型源自下列第三方项目与数据集，使用、再分发编译后的模型时须同时遵守其许可：

| 组件 | 来源 | 许可 |
|-|-|-|
| 模型代码 | [rhasspy/piper](https://github.com/rhasspy/piper) | MIT |
| 音色 en_US-lessac-medium | [Blizzard 2013 Lessac dataset](https://www.cstr.ed.ac.uk/projects/blizzard/2013/lessac_blizzard2013/) | See dataset license |
| 音色 zh_CN-chaowen-medium | [OHF-Voice/voice-datasets](https://github.com/OHF-Voice/voice-datasets) | CC0 |
| 音色 zh_CN-huayan-* | [PlayVoice/HuaYan_TTS](https://github.com/PlayVoice/HuaYan_TTS) | Not stated in the model card |
| 音色 zh_CN-xiao_ya-medium | BZNSYP (DataBaker) | Non-commercial |
