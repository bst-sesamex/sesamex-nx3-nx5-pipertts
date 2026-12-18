[English](./README.md) | 简体中文

# Piper TTS 评测说明

本文说明本仓库性能与精度数据的测试方法。

## 准备

- 板卡：NX-3（A1000）或 NX-5（C1200），已安装 libbsnnrt 0.13.0 与 PyBSNN。
- `model/<芯片>/` 下的模型包已通过 `sh tools/verify.sh --chip <芯片>` 校验。

## NPU 推理基准

2026-12-18 · libbsnnrt 0.13.0 · 固件 master-v8.0.0 · 自动选核。

| 板卡 | 系统 | 内核 | bstnpu 驱动 |
|---|---|---|---|
| Kalos (A1000) | 2.1.0_20261117-001338_371859 | 5.10.59+2.0.0-rt52 | 0.1.5 |
| Aura (C1200) | V2.1.1_20261210-224245_391612 | 6.1.64-rt17 | 0.2.3 |

单次调用输出 1024 个音频采样点。折算速率仅描述上述计算量。每个模型包使用随机输入，batch 为 1。首次预热后，在板端用单调时钟仅测量 `bsnn_run` 和 `bsnn_wait`，不计输入复制、显式内存同步及 CPU 前后处理。每轮执行 N 次并计算平均时延，取 3 轮平均时延的中位数。每秒折算次数为 1000 除以时延（毫秒）。

先独立探测两次调用的平均时延。低于 15 ms、15 至不足 80 ms、80 至不足 300 ms、300 ms 及以上分别使用 50、20、8、3 次。单包折算速率由工具使用未舍入时延计算。多包使用各段报告中的毫秒值相加。稳定性测试另行连续运行至少 5 秒，按执行状态统计调用次数。数字链接指向逐包报告。本次测试不验证精度。

| 模型 | 包数 | NX-3 A1000（ms / 折算次/秒） | NX-5 C1200（ms / 折算次/秒） |
|---|---:|---:|---:|
| `en_US-lessac-medium` | 1 | 5.461 / 183.13 ([1](../benchmarks/a1000/en_US-lessac-medium-a1000/tts.md)) | 4.533 / 220.60 ([1](../benchmarks/c1200/en_US-lessac-medium-c1200/tts.md)) |
| `zh_CN-chaowen-medium` | 1 | 5.463 / 183.04 ([1](../benchmarks/a1000/zh_CN-chaowen-medium-a1000/tts.md)) | 4.537 / 220.41 ([1](../benchmarks/c1200/zh_CN-chaowen-medium-c1200/tts.md)) |
| `zh_CN-huayan-medium` | 1 | 5.462 / 183.09 ([1](../benchmarks/a1000/zh_CN-huayan-medium-a1000/tts.md)) | 4.536 / 220.47 ([1](../benchmarks/c1200/zh_CN-huayan-medium-c1200/tts.md)) |
| `zh_CN-huayan-x_low` | 1 | 4.803 / 208.18 ([1](../benchmarks/a1000/zh_CN-huayan-x_low-a1000/tts.md)) | 4.064 / 246.07 ([1](../benchmarks/c1200/zh_CN-huayan-x_low-c1200/tts.md)) |
| `zh_CN-xiao_ya-medium` | 1 | 5.464 / 183.00 ([1](../benchmarks/a1000/zh_CN-xiao_ya-medium-a1000/tts.md)) | 4.537 / 220.40 ([1](../benchmarks/c1200/zh_CN-xiao_ya-medium-c1200/tts.md)) |

### 复测步骤

在目标板安装 g++（C++17）、libbsnnrt 和 libbsrpc 开发文件。从仓库根目录在 Bash 中执行，按板卡选择一个平台。

```bash
CHIP=c1200  # Aura: c1200, Kalos: a1000
sh tools/bench/build.sh
sh tools/verify.sh --chip "$CHIP" en_US-lessac-medium
sh tools/benchmark.sh en_US-lessac-medium --chip "$CHIP"
```
