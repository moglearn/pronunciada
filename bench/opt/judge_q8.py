"""Store a second scoring network in 8 bits: python bench/opt/judge_q8.py IN.onnx OUT.onnx

Every matrix of the network goes from float16 to int8 with one scale per output column. ONNX Runtime unpacks them when
the file is loaded, so the arithmetic, the speed and the memory stay the same and only the file halves (4.0 to 2.2 MB).
The unpacking is a cast and a product on purpose. With DequantizeLinear some builds of ONNX Runtime put rounded
products in place of the matrix products, and then C++ and Python differed by 0.002.
Used for the added languages (results/extended_languages.md, "Smaller files").
"""
import os
import sys

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper


def convert(source: str, target: str) -> int:
    model = onnx.load(source)
    graph = model.graph
    keep, packed, unpack = [], [], []
    for t in graph.initializer:
        a = numpy_helper.to_array(t)
        if t.data_type != TensorProto.FLOAT16 or a.ndim != 2 or a.size < 4096:
            keep.append(t)
            continue
        a = a.astype(np.float32)
        scale = np.abs(a).max(0) / 127
        scale[scale == 0] = 1
        packed += [numpy_helper.from_array(np.clip(np.rint(a / scale), -127, 127).astype(np.int8), t.name + "_q"),
                   numpy_helper.from_array(scale, t.name + "_s")]
        users = [n for n in graph.node if t.name in n.input]
        assert users and all(n.op_type == "Cast" for n in users), t.name
        for n in users:
            whole = f"{t.name}_f{len(unpack)}"
            unpack += [helper.make_node("Cast", [t.name + "_q"], [whole], name=whole, to=TensorProto.FLOAT),
                       helper.make_node("Mul", [whole, t.name + "_s"], [n.output[0]], name=whole + "_mul")]
            graph.node.remove(n)
    del graph.initializer[:]
    graph.initializer.extend(keep + packed)
    rest = list(graph.node)
    del graph.node[:]
    graph.node.extend(unpack + rest)
    onnx.checker.check_model(model)
    onnx.save(model, target)
    return len(packed) // 2


if __name__ == "__main__":
    n = convert(*sys.argv[1:3])
    print(f"{n} matrices, {os.path.getsize(sys.argv[1]) / 1e6:.2f} -> {os.path.getsize(sys.argv[2]) / 1e6:.2f} MB")
