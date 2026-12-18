"""Extract the static flow+decoder vocoder subgraph from a PiperTTS ONNX model
and rewrite it for BST A1000B0 (BSTNNX 8.3.1):
1. Strip upstream dynamic SDP/NonZero/ScatterND/RandomNormalLike nodes (`flow+dec`).
2. Lift 3D [1, C, L] tensors/convs to 4D NCHW [1, C, 1, L].
3. Replace ConvTranspose1d (strides 8/4) with Conv2d(1x3) + Reshape + Transpose + Reshape.
4. Replace dilated/wide Conv2d (dw > 1 or kw > 7) with Concat-pad + Slice + Conv1x1 + Add.
"""
import argparse
import copy
from pathlib import Path
import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper, shape_inference
import onnxruntime as ort
import onnxsim


def get_ort_shapes(model, feed):
    m_tmp = copy.deepcopy(model)
    init_s = {t.name for t in m_tmp.graph.initializer}
    seen = {o.name for o in m_tmp.graph.output}
    for n in m_tmp.graph.node:
        for t in n.output:
            if t and t not in seen and t not in init_s:
                seen.add(t)
                m_tmp.graph.output.append(helper.make_tensor_value_info(t, TensorProto.FLOAT, None))
    sess = ort.InferenceSession(m_tmp.SerializeToString(), providers=["CPUExecutionProvider"])
    outs = sess.run(None, feed)
    return {o.name: list(arr.shape) for o, arr in zip(sess.get_outputs(), outs)}


def convert_piper_to_4d(src_onnx: Path, out_onnx: Path, l_in: int = 4):
    m0 = onnx.load(str(src_onnx))
    inits0 = {t.name: numpy_helper.to_array(t) for t in m0.graph.initializer}
    c_zp = 192
    for nn in m0.graph.node:
        if nn.name == "/flow/flows.6/Split":
            c_zp = int(np.sum(inits0[nn.input[1]]))
            break

    ext = onnx.utils.Extractor(m0)
    sub = ext.extract_model(["/Add_output_0", "/Cast_2_output_0"], ["output"])
    sub.graph.initializer.append(numpy_helper.from_array(np.ones((1, 1, l_in), dtype=np.float32), name="/Cast_2_output_0"))
    for n in sub.graph.node:
        for i, x in enumerate(n.input):
            if x == "/Add_output_0":
                n.input[i] = "z_p"
    del sub.graph.input[:]
    sub.graph.input.append(helper.make_tensor_value_info("z_p", TensorProto.FLOAT, [1, c_zp, l_in]))
    sub = shape_inference.infer_shapes(sub)
    m_3d, ok = onnxsim.simplify(sub, overwrite_input_shapes={"z_p": [1, c_zp, l_in]})
    assert ok, f"onnxsim failed for {src_onnx}"

    # 3D -> 4D
    init_map = {t.name: numpy_helper.to_array(t) for t in m_3d.graph.initializer}
    conv_w = {n.input[1] for n in m_3d.graph.node if n.op_type in ("Conv", "ConvTranspose") and len(n.input) > 1}
    slice_axes = {n.input[3] for n in m_3d.graph.node if n.op_type == "Slice" and len(n.input) >= 4 and n.input[3]}
    new_inits = {}
    for k, arr in init_map.items():
        if k in conv_w and arr.ndim == 3:
            new_inits[k] = arr[:, :, None, :]
        elif k in slice_axes:
            a = arr.copy()
            a[a == 2] = 3
            new_inits[k] = a
        elif arr.ndim == 3:
            new_inits[k] = arr[:, :, None, :]
        else:
            new_inits[k] = arr
    del m_3d.graph.initializer[:]
    for k, v in new_inits.items():
        m_3d.graph.initializer.append(numpy_helper.from_array(v, name=k))

    new_nodes = []
    for n in m_3d.graph.node:
        if n.op_type in ("Conv", "ConvTranspose"):
            for a in n.attribute:
                if a.name in ("dilations", "kernel_shape", "strides") and len(a.ints) == 1:
                    a.ints[:] = [1, a.ints[0]]
                elif a.name == "pads" and len(a.ints) == 2:
                    a.ints[:] = [0, a.ints[0], 0, a.ints[1]]
            new_nodes.append(n)
        elif n.op_type == "Unsqueeze" and n.output[0] == "output":
            new_nodes.append(helper.make_node("Identity", [n.input[0]], ["output"], name=n.name))
        else:
            new_nodes.append(n)
    del m_3d.graph.node[:]
    m_3d.graph.node.extend(new_nodes)
    del m_3d.graph.value_info[:]
    del m_3d.graph.input[:]
    m_3d.graph.input.append(helper.make_tensor_value_info("z_p", TensorProto.FLOAT, [1, c_zp, 1, l_in]))
    del m_3d.graph.output[:]
    m_3d.graph.output.append(helper.make_tensor_value_info("output", TensorProto.FLOAT, [1, 1, 1, l_in * 256]))
    m = shape_inference.infer_shapes(m_3d)

    # ConvTranspose -> Conv1x3 + Reshape + Transpose + Reshape
    feed = {"z_p": np.zeros((1, c_zp, 1, l_in), dtype=np.float32)}
    vi_4d = get_ort_shapes(m, feed)
    init_map = {t.name: numpy_helper.to_array(t) for t in m.graph.initializer}
    new_nodes, extra_inits, idx = [], {}, 0
    for n in m.graph.node:
        if n.op_type == "ConvTranspose":
            attrs = {a.name: (list(a.ints) if a.ints else a.i) for a in n.attribute}
            K, S, P = attrs["kernel_shape"][1], attrs["strides"][1], attrs["pads"][1]
            W = init_map[n.input[1]]
            C_in, C_out = W.shape[0], W.shape[1]
            W_conv = np.zeros((C_out * S, C_in, 1, 3), dtype=np.float32)
            for kx in (0, 1, 2):
                for r in range(S):
                    k = (1 - kx) * S + r + P
                    if 0 <= k < K:
                        W_conv[r::S, :, 0, kx] = W[:, :, 0, k].T
            w_name = f"{n.name}_cw_{idx}"
            extra_inits[w_name] = W_conv
            c_ins = [n.input[0], w_name]
            if len(n.input) > 2 and n.input[2]:
                b_name = f"{n.name}_cb_{idx}"
                extra_inits[b_name] = np.repeat(init_map[n.input[2]], S).astype(np.float32)
                c_ins.append(b_name)
            L = vi_4d[n.input[0]][3]
            s1, s2 = f"{n.name}_s1_{idx}", f"{n.name}_s2_{idx}"
            extra_inits[s1] = np.array([1, C_out, S, L], dtype=np.int64)
            extra_inits[s2] = np.array([1, C_out, 1, L * S], dtype=np.int64)
            co, r1, tr = f"{n.name}_co_{idx}", f"{n.name}_r1_{idx}", f"{n.name}_tr_{idx}"
            new_nodes.append(helper.make_node("Conv", c_ins, [co], kernel_shape=[1, 3], strides=[1, 1], pads=[0, 1, 0, 1], dilations=[1, 1], group=1))
            new_nodes.append(helper.make_node("Reshape", [co, s1], [r1]))
            new_nodes.append(helper.make_node("Transpose", [r1], [tr], perm=[0, 1, 3, 2]))
            new_nodes.append(helper.make_node("Reshape", [tr, s2], list(n.output)))
            idx += 1
        else:
            new_nodes.append(n)
    del m.graph.node[:]
    m.graph.node.extend(new_nodes)
    for k, v in extra_inits.items():
        m.graph.initializer.append(numpy_helper.from_array(v, name=k))
    del m.graph.value_info[:]
    m = shape_inference.infer_shapes(m)

    # Dilated convs -> Concat + Slice + Conv1x1 + Add
    vi_4d = get_ort_shapes(m, feed)
    init_map = {t.name: numpy_helper.to_array(t) for t in m.graph.initializer}
    new_nodes, extra_inits, uid = [], {}, 0
    for n in m.graph.node:
        if n.op_type == "Conv":
            a = {x.name: list(x.ints) if x.ints else x.i for x in n.attribute}
            kw, dw = a["kernel_shape"][1], a["dilations"][1]
            if kw > 7 or dw > 1:
                P = a["pads"][1]
                C_in, L = vi_4d[n.input[0]][1], vi_4d[n.input[0]][3]
                W = init_map[n.input[1]]
                B = init_map[n.input[2]] if len(n.input) > 2 and n.input[2] else None
                zn = f"dz_{uid}"
                extra_inits[zn] = np.zeros((1, C_in, 1, P), dtype=np.float32)
                po = f"{n.name}_pad_{uid}"
                new_nodes.append(helper.make_node("Concat", [zn, n.input[0], zn], [po], axis=3))
                ax = f"da_{uid}"
                extra_inits[ax] = np.array([3], dtype=np.int64)
                taps = []
                for j in range(kw):
                    sn, en = f"ds_{uid}_{j}", f"de_{uid}_{j}"
                    extra_inits[sn] = np.array([j * dw], dtype=np.int64)
                    extra_inits[en] = np.array([j * dw + L], dtype=np.int64)
                    slo = f"{n.name}_sl_{uid}_{j}"
                    new_nodes.append(helper.make_node("Slice", [po, sn, en, ax], [slo]))
                    wn = f"dw_{uid}_{j}"
                    extra_inits[wn] = W[:, :, :, j : j + 1].copy()
                    ci = [slo, wn] + ([n.input[2]] if j == 0 and B is not None else [])
                    co = f"{n.name}_c1_{uid}_{j}"
                    new_nodes.append(helper.make_node("Conv", ci, [co], kernel_shape=[1, 1], strides=[1, 1], pads=[0, 0, 0, 0], dilations=[1, 1], group=a.get("group", 1)))
                    taps.append(co)
                cur = taps[0]
                for j in range(1, len(taps)):
                    ao = n.output[0] if j == len(taps) - 1 else f"{n.name}_ad_{uid}_{j}"
                    new_nodes.append(helper.make_node("Add", [cur, taps[j]], [ao]))
                    cur = ao
                uid += 1
                continue
        new_nodes.append(n)
    del m.graph.node[:]
    m.graph.node.extend(new_nodes)
    for k, v in extra_inits.items():
        m.graph.initializer.append(numpy_helper.from_array(v, name=k))
    del m.graph.value_info[:]
    m = shape_inference.infer_shapes(m)
    onnx.checker.check_model(m)
    out_onnx.parent.mkdir(parents=True, exist_ok=True)
    onnx.save(m, str(out_onnx))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--onnx", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--len", type=int, default=4)
    args = ap.parse_args()
    convert_piper_to_4d(args.onnx, args.out, args.len)
