English | [简体中文](./README_cn.md)

# Piper TTS model conversion

The packages under `model/` are compiled from the configs in `configs/` with the BSTNNX 8.3.1 toolchain (`bstnnx_run`, compiler version `8.3.1-de1720ad`). Training code is not part of this repository.

## Upstream pretrained weights

- Official Piper voice ONNX checkpoints (`en_US-lessac-medium`, `zh_CN-huayan-x_low`, `zh_CN-huayan-medium`, `zh_CN-chaowen-medium`, `zh_CN-xiao_ya-medium`): https://huggingface.co/rhasspy/piper-voices (upstream: https://github.com/rhasspy/piper)

## Steps

1. **Float model.** The float ONNX used for every released package is included under `assets/` and referenced by `model_path` in its config. The scripts below export it again from the upstream checkpoint if needed.
2. **Calibration data.** Calibration data is not included. Place the calibration data in the directory specified by `input_data_set_path` (column *Calibration input* below): images for `image_folder_data_reader`, `.npy` files for `npy_folder_data_reader`. Configs marked *random* use `random_data_reader` and need no data. For split models, the calibration data of a later part is the quantized output of the previous part on the same inputs.
3. **Compile**　Run the following commands from the repository root on a host with BSTNNX 8.3.1.

```bash
cd conversion
bstnnx_run --config configs/a1000/en_US-lessac-medium-a1000/tts.yaml
bstnnx_run --config configs/c1200/en_US-lessac-medium-c1200/tts.yaml
```

4. **Verify the output**　Test the new package in a separate directory. Keep the distributed files and checksums intact. When publishing a new version, update the packages, configs, checksum records and test reports together.

Paths in the scripts and configs are relative to `conversion/`; the export scripts expect the upstream code, checkpoints and intermediate files under `./work/`. Adjust them to your environment.

## Scripts

- [`prepare_piper_4d.py`](./prepare_piper_4d.py): Extract the static flow+decoder vocoder subgraph from a PiperTTS ONNX model.

## Configs

| Chip | Package | Config | Float model (`model_path`) | Shipped | Calibration input |
|-|-|-|-|-|-|
| A1000 | `en_US-lessac-medium-a1000` | [configs/a1000/en_US-lessac-medium-a1000/tts.yaml](configs/a1000/en_US-lessac-medium-a1000/tts.yaml) | `./assets/en_US-lessac-medium/en_US-lessac-medium_flow_dec_4d.onnx` | yes | .npy `./calib/z_p_192` |
| C1200 | `en_US-lessac-medium-c1200` | [configs/c1200/en_US-lessac-medium-c1200/tts.yaml](configs/c1200/en_US-lessac-medium-c1200/tts.yaml) | `./assets/en_US-lessac-medium/en_US-lessac-medium_flow_dec_4d.onnx` | yes | .npy `./calib/z_p_192` |
| A1000 | `zh_CN-chaowen-medium-a1000` | [configs/a1000/zh_CN-chaowen-medium-a1000/tts.yaml](configs/a1000/zh_CN-chaowen-medium-a1000/tts.yaml) | `./assets/zh_CN-chaowen-medium/zh_CN-chaowen-medium_flow_dec_4d_noax0.onnx` | yes | random |
| C1200 | `zh_CN-chaowen-medium-c1200` | [configs/c1200/zh_CN-chaowen-medium-c1200/tts.yaml](configs/c1200/zh_CN-chaowen-medium-c1200/tts.yaml) | `./assets/zh_CN-chaowen-medium/zh_CN-chaowen-medium_flow_dec_4d_noax0.onnx` | yes | random |
| A1000 | `zh_CN-huayan-medium-a1000` | [configs/a1000/zh_CN-huayan-medium-a1000/tts.yaml](configs/a1000/zh_CN-huayan-medium-a1000/tts.yaml) | `./assets/zh_CN-huayan-medium/huayan_flow_dec_4d_nodil.onnx` | yes | .npy `./calib/z_p_192` |
| C1200 | `zh_CN-huayan-medium-c1200` | [configs/c1200/zh_CN-huayan-medium-c1200/tts.yaml](configs/c1200/zh_CN-huayan-medium-c1200/tts.yaml) | `./assets/zh_CN-huayan-medium/huayan_flow_dec_4d_nodil.onnx` | yes | .npy `./calib/z_p_192` |
| A1000 | `zh_CN-huayan-x_low-a1000` | [configs/a1000/zh_CN-huayan-x_low-a1000/tts.yaml](configs/a1000/zh_CN-huayan-x_low-a1000/tts.yaml) | `./assets/zh_CN-huayan-x_low/zh_CN-huayan-x_low_flow_dec_4d.onnx` | yes | .npy `./calib/z_p_96` |
| C1200 | `zh_CN-huayan-x_low-c1200` | [configs/c1200/zh_CN-huayan-x_low-c1200/tts.yaml](configs/c1200/zh_CN-huayan-x_low-c1200/tts.yaml) | `./assets/zh_CN-huayan-x_low/zh_CN-huayan-x_low_flow_dec_4d.onnx` | yes | .npy `./calib/z_p_96` |
| A1000 | `zh_CN-xiao_ya-medium-a1000` | [configs/a1000/zh_CN-xiao_ya-medium-a1000/tts.yaml](configs/a1000/zh_CN-xiao_ya-medium-a1000/tts.yaml) | `./assets/zh_CN-xiao_ya-medium/zh_CN-xiao_ya-medium_flow_dec_4d_noax0.onnx` | yes | random |
| C1200 | `zh_CN-xiao_ya-medium-c1200` | [configs/c1200/zh_CN-xiao_ya-medium-c1200/tts.yaml](configs/c1200/zh_CN-xiao_ya-medium-c1200/tts.yaml) | `./assets/zh_CN-xiao_ya-medium/zh_CN-xiao_ya-medium_flow_dec_4d_noax0.onnx` | yes | random |

## Input format

`Quant.inputs[].image_process_config` in each config defines the color conversion, mean and scale that the compiled model applies on the NPU. The runtimes feed the raw planar uint8 image described by the package `.meta`; they must not repeat these steps.
