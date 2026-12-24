"""Rewrite the speech model's graph so that it runs faster on a CPU, with the same trained weights.

    python -m bench.opt.fastgraph IN.onnx OUT.onnx [--steps act,point,conv,depth,level]

Steps (all by default):

  act     the encoder's activation, log(1 + e^(x - a)) - 0.08 x - c, in 8 operations instead of 12.
          The guard against overflow stays: values reach 126 inside this model and e^x ends at 88.
  point   the front end's two 1 x 1 convolutions as matrix products with 8-bit weights
  conv    its 32 -> 128 convolution, 3 x 3, as one matrix product with 8-bit weights
  depth   its 7 x 7 per-channel convolution as a one-dimensional one (the same numbers)
  level   matrix products take their input in 8 bits, block by block (accuracy_level 4 of
          MatMulNBits), instead of unpacking the weights to 32-bit float

`act` and `depth` change nothing but rounding. The other three round the inputs of matrix products;
what that costs is measured in results/speed_2026-12-24.md."""
from __future__ import annotations

import argparse
import collections

import numpy as np
import onnx
from onnx import helper as h
from onnx import numpy_helper as nh

STEPS = ("act", "point", "conv", "depth", "level")
BANDS = 19                      # frequency rows left after the front end's strides
FAR = 2 ** 40


class Graph:
    def __init__(self, model):
        self.m, self.g = model, model.graph
        self.index()

    def index(self):
        self.prod = {o: n for n in self.g.node for o in n.output}
        self.use = collections.defaultdict(list)
        for n in self.g.node:
            for i in n.input:
                self.use[i].append(n)
        self.init = {t.name: t for t in self.g.initializer}

    def tensor(self, name):
        """The constant behind `name`, through a Cast (the file keeps large tensors in float16)."""
        if name in self.init:
            return nh.to_array(self.init[name])
        n = self.prod.get(name)
        if n is None:
            return None
        if n.op_type == "Constant":
            return nh.to_array(n.attribute[0].t)
        if n.op_type == "Cast":
            a = self.tensor(n.input[0])
            return None if a is None else a.astype(np.float32)
        return None

    def scalar(self, name):
        a = self.tensor(name)
        return float(a) if a is not None and a.size == 1 else None

    def const(self, name, value):
        self.g.initializer.append(nh.from_array(np.asarray(value), name))
        return name

    def replace(self, put):
        """put: {id(node): [nodes]}; the nodes stand in for the old one, at its place."""
        new = [q for n in self.g.node for q in put.get(id(n), [n])]
        del self.g.node[:]
        self.g.node.extend(new)
        self.prune()
        self.index()

    def prune(self):
        need = {o.name for o in self.g.output}
        for n in self.g.node:                       # what the branches of an If read from outside
            for a in n.attribute:
                if a.HasField("g"):
                    need |= {i for q in a.g.node for i in q.input} | {o.name for o in a.g.output}
        keep = []
        for n in reversed(self.g.node):
            if any(o in need for o in n.output):
                keep.append(n)
                need |= set(n.input)
        del self.g.node[:]
        self.g.node.extend(keep[::-1])
        kept = [t for t in self.g.initializer if t.name in need]
        del self.g.initializer[:]
        self.g.initializer.extend(kept)


def activation(G):
    """log(1 + e^(x - a)) - s x - c is log(e^z + e^k) - s z with z = x + k - a and
    k = -(s a + c) / (1 - s): one shift, which joins the bias in front, and no constant at the end.
    max(..., z) and min(z, 80) keep it right where e^z would overflow."""
    put = {}
    G.const("act_top", np.float32(80))
    one = lambda name: G.use[name][0]
    for log in [n for n in G.g.node if n.op_type == "Log"]:
        e = next(G.prod[i] for i in G.prod[log.input[0]].input if i in G.prod and G.prod[i].op_type == "Exp")
        inner = G.prod[e.input[0]]
        if inner.op_type == "Neg":                  # max(0, x - a) + log(1 + e^-|x - a|)
            sub = G.prod[G.prod[G.prod[inner.input[0]].input[0]].input[1]]
            total = one(log.output[0])
        else:                                       # log(1 + e^(x - a)), and x - a where that is infinite
            sub, n = inner, one(log.output[0])
            cast = n.output[0] if n.op_type == "Cast" else log.output[0]
            total = next(u for u in G.use[cast] if u.op_type == "Where")
        x, a = sub.input[0], G.scalar(sub.input[1])
        s1 = one(total.output[0])
        mul = G.prod[s1.input[1]]
        s2 = one(s1.output[0])
        ops = (sub.op_type, total.op_type, s1.op_type, mul.op_type, s2.op_type)
        if ops not in (("Sub", "Add", "Sub", "Mul", "Sub"), ("Sub", "Where", "Sub", "Mul", "Sub")) or x not in mul.input:
            raise ValueError(f"{log.name}: not the expected activation {ops}")
        slope = next(G.scalar(i) for i in mul.input if i != x)
        c = G.scalar(s2.input[1])
        k = -(slope * a + c) / (1 - slope)
        o, shift, src = s2.output[0], np.float32(k - a), x
        z = o + "/z"
        before = G.prod.get(x)
        if before is not None and before.op_type == "Add" and len(G.use[x]) == 2:
            bias = [i for i in before.input if G.tensor(i) is not None]
            if len(bias) == 1:
                shift = (G.tensor(bias[0]).astype(np.float64) + (k - a)).astype(np.float32)
                src = next(i for i in before.input if i != bias[0])
        put[id(s2)] = [
            h.make_node("Add", [src, G.const(z + "b", shift)], [z], name=z),
            h.make_node("Min", [z, "act_top"], [z + "0"], name=z + "/Min"),
            h.make_node("Exp", [z + "0"], [z + "1"], name=z + "/Exp"),
            h.make_node("Add", [z + "1", G.const(z + "k", np.float32(np.exp(k)))], [z + "2"], name=z + "/Add"),
            h.make_node("Log", [z + "2"], [z + "3"], name=z + "/Log"),
            h.make_node("Max", [z + "3", z], [z + "4"], name=z + "/Max"),
            h.make_node("Mul", [z, G.const(z + "s", np.float32(-slope))], [z + "5"], name=z + "/Mul"),
            h.make_node("Add", [z + "4", z + "5"], [o], name=z + "/Sum")]
    G.replace(put)
    return len(put)


def product(G, x, W, out, name, block=32):
    """x @ W with 8-bit weights, one step size per block of `block` inputs and output column."""
    K, N = W.shape
    nb = -(-K // block)
    w = np.zeros((N, nb * block), np.float32)
    w[:, :K] = W.T
    w = w.reshape(N, nb, block)
    top = np.take_along_axis(w, np.abs(w).argmax(-1)[..., None], -1)[..., 0]
    s = np.where(top == 0, 1, -top / 128).astype(np.float32)     # the largest value takes -128
    q = np.clip(np.round(w / s[..., None]) + 128, 0, 255).astype(np.uint8)
    return h.make_node("MatMulNBits", [x, G.const(name + "_q", q), G.const(name + "_s", s.reshape(-1))], [out],
                       name=name, domain="com.microsoft", K=K, N=N, bits=8, block_size=block)


def front(G, steps):
    put = {}
    for n in G.g.node:
        if n.op_type != "Conv" or "encoder_embed" not in n.name:
            continue
        o, W, b = n.output[0], G.tensor(n.input[1]), G.tensor(n.input[2])
        W, b = W.astype(np.float32), b.astype(np.float32)
        if "pointwise" in n.name and "point" in steps:
            put[id(n)] = [
                h.make_node("Transpose", [n.input[0]], [o + "/t"], name=o + "/t", perm=[0, 2, 3, 1]),
                product(G, o + "/t", W[:, :, 0, 0].T, o + "/m", o + "/mm"),
                h.make_node("Add", [o + "/m", G.const(o + "/b", b)], [o + "/n"], name=o + "/n"),
                h.make_node("Transpose", [o + "/n"], [o], name=o + "/back", perm=[0, 3, 1, 2])]
        elif W.shape == (128, 32, 3, 3) and "conv" in steps:
            nodes, parts = [h.make_node("Transpose", [n.input[0]], [o + "/t"], name=o + "/t",
                                                  perm=[0, 2, 3, 1])], []
            axes, stride = G.const(o + "/axes", np.array([1, 2])), G.const(o + "/stride", np.array([1, 2]))
            for t in range(3):
                for f in range(3):
                    p = f"{o}/p{t}{f}"
                    nodes.append(h.make_node("Slice", [
                        o + "/t", G.const(p + "a", np.array([t, f])),
                        G.const(p + "b", np.array([t - 2 if t < 2 else FAR, f - 2 if f < 2 else FAR])),
                        axes, stride], [p], name=p))
                    parts.append(p)
            nodes += [h.make_node("Concat", parts, [o + "/x"], name=o + "/x", axis=3),
                      product(G, o + "/x", W.transpose(2, 3, 1, 0).reshape(288, 128), o + "/m", o + "/mm"),
                      h.make_node("Add", [o + "/m", G.const(o + "/b", b)], [o + "/n"], name=o + "/n"),
                      h.make_node("Transpose", [o + "/n"], [o], name=o + "/back", perm=[0, 3, 1, 2])]
            put[id(n)] = nodes
        elif W.shape == (128, 1, 7, 7) and "depth" in steps:
            # its kernel holds each 7 x 7 one 19 times, shifted; stored once and spread out on loading
            at = np.full((BANDS, BANDS, 7), 49)
            for f in range(BANDS):
                for q in range(7):
                    if 0 <= f + q - 3 < BANDS:
                        at[f, f + q - 3] = np.arange(7) * 7 + q
            small = np.concatenate([W.reshape(128, 49), np.zeros((128, 1), np.float32)], 1)
            r1 = G.const(o + "/r1", np.array([0, 128 * BANDS, -1]))
            r2 = G.const(o + "/r2", np.array([0, 128, BANDS, -1]))
            put[id(n)] = [
                h.make_node("Gather", [G.const(o + "/W0", small), G.const(o + "/at", at.reshape(-1))], [o + "/W1"],
                            name=o + "/W1", axis=1),
                h.make_node("Reshape", [o + "/W1", G.const(o + "/r0", np.array([128 * BANDS, BANDS, 7]))],
                            [o + "/W"], name=o + "/W"),
                h.make_node("Transpose", [n.input[0]], [o + "/t"], name=o + "/t", perm=[0, 1, 3, 2]),
                h.make_node("Reshape", [o + "/t", r1], [o + "/u"], name=o + "/u"),
                h.make_node("Conv", [o + "/u", o + "/W",
                                     G.const(o + "/b", np.repeat(b, BANDS))], [o + "/v"], name=o + "/v",
                            group=128, pads=[3, 3]),
                h.make_node("Reshape", [o + "/v", r2], [o + "/w"], name=o + "/w"),
                h.make_node("Transpose", [o + "/w"], [o], name=o + "/back", perm=[0, 1, 3, 2])]
    G.replace(put)
    return len(put)


def levels(G):
    """Level 4 everywhere but on the last product of the convolution modules: those 32 carry most of the
    rounding error (results/speed_2026-12-24.md) and little of the time."""
    k = 0
    for n in G.g.node:
        if n.op_type == "MatMulNBits":
            for a in [a for a in n.attribute if a.name == "accuracy_level"]:
                n.attribute.remove(a)
            if "conv_module" in n.name and "out_proj" in n.name:
                continue
            n.attribute.append(h.make_attribute("accuracy_level", 4))
            k += 1
    return k


def rewrite(model, steps=STEPS):
    G = Graph(model)
    done = {}
    if "act" in steps:
        done["act"] = activation(G)
    if set(steps) & {"point", "conv", "depth"}:
        done["front"] = front(G, steps)
    if "level" in steps:
        done["level"] = levels(G)
    return model, done


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("src")
    p.add_argument("out")
    p.add_argument("--steps", default=",".join(STEPS))
    a = p.parse_args(argv)
    m, done = rewrite(onnx.load(a.src), tuple(s for s in a.steps.split(",") if s))
    onnx.save(m, a.out)
    print(a.out, done, f"{m.ByteSize() / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
