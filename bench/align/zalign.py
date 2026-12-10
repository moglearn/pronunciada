"""Phone boundaries from ZIPA's CTC output (research code).

segment(): full-duration segmentation. ZIPA (CR-CTC) keeps a usable distribution over phones in most
frames, also where blank wins. So: drop blank, renormalise, and run a plain left-to-right Viterbi over the
expected tokens (no blank state), with an optional silence state between words and at the ends. Four
passes of the model on audio delayed by 0 / 5 / 10 / 15 ms are interleaved to a 5 ms grid.
"""
import json, os, numpy as np
from pronunciada.acoustic import load_tokens
from pronunciada.audio import load_audio

TOK = load_tokens(); TID = {t: i for i, t in enumerate(TOK)}
STEP = 0.005
_A = os.environ.get("ALIGN_ACT", "0.08,-2.0,0.3")          # the pause rule of segment(); ALIGN_ACT=off gives the first version
ACT = None if _A in ("", "off") else tuple(float(x) for x in _A.split(","))

def flat_target(tgt):
    """-> tokens [(token id, phone index)], phones [(ipa, word index)], words [text]"""
    toks, phones, words = [], [], []; nsyl = [0]
    for wi, w in enumerate(tgt["words"]):
        words.append(w["text"])
        for s in w["syllables"]:
            nsyl[0] += 1
            for p in s["phones"]:
                pi = len(phones); phones.append((p["ipa"], wi, nsyl[0] - 1))
                for ch in p["ipa"]:
                    if ch in TID: toks.append((TID[ch], pi))
    return toks, phones, words

def grid(z, shifts=(0, 1, 2, 3), centre=0.04):
    """Interleave the shifted passes -> (log-posteriors [G, V] on a 5 ms grid, time of grid step 0)."""
    lps = [z[f"lp{k}"].astype(np.float32) for k in shifts]
    if "cols" in z and lps[0].shape[1] != len(TOK):          # compact cache: put the kept columns back
        cols = np.asarray(z["cols"]); full = []
        for x in lps:
            f = np.full((len(x), len(TOK)), -20.0, np.float32); f[:, cols] = x; full.append(f)
        lps = full
    n = len(shifts); T = min(len(x) for x in lps)
    step = 0.02 / n
    # pass k was computed on audio delayed by k * 5 ms: its frame t is centred at t * 0.02 + centre - k * 0.005
    order = sorted(range(n), key=lambda k: -shifts[k])          # most delayed first = earliest time
    G = np.empty((T * n, lps[0].shape[1]), np.float32)
    for j, k in enumerate(order): G[j::n] = lps[k][:T]
    t0 = centre - shifts[order[0]] * 0.005
    return G, t0, step

def energy_db(wav, t0, step, G, win=0.025):
    n = int(win * 16000); c = (t0 + step * np.arange(G)) * 16000
    cs = np.concatenate([[0.0], np.cumsum(wav.astype(np.float64) ** 2)])
    a = np.clip((c - n / 2).astype(int), 0, len(wav)); b = np.clip((c + n / 2).astype(int), 0, len(wav))
    e = (cs[b] - cs[a]) / np.maximum(b - a, 1)
    return 10 * np.log10(e + 1e-10)

def segment(z, tgt, wav=None, shifts=(0, 1, 2, 3), temp=1.0, sil_thr=-35.0, sil_w=4.0, sil_pen=0.0, min_steps=1,
            smooth=0, blank_w=0.0, centre=0.04, act=None):
    """act = (seconds, threshold, width, dB): a second sign of silence, from the model itself. Where no frame
    within that many seconds gives the phones more than 10 ** threshold of the probability, and the audio is more than
    -dB below the recording's loud level, it is a pause. Energy alone (sil_thr) misses pauses in recordings with
    background noise; the model alone would call the middle of a long vowel a pause."""
    toks, phones, words = flat_target(tgt); act = act or ACT
    L, t0, step = grid(z, shifts, centre)
    Gn = len(L)
    nb = L - np.log1p(-np.minimum(np.exp(L[:, :1]), 1 - 1e-6))        # renormalised without blank
    if smooth:
        k = np.ones(smooth) / smooth
        nb = np.stack([np.convolve(nb[:, v], k, mode="same") for v in range(nb.shape[1])], 1)
    if wav is not None:
        e = energy_db(wav, t0, step, Gn); e = e - np.percentile(e, 95)
        x = (e - sil_thr) / sil_w
        if act:
            k = max(1, int(round(act[0] / step))); m = 1 - np.minimum(np.exp(L[:, 0]), 1 - 1e-6)
            pad = np.pad(m, k, mode="edge"); v = np.max(np.lib.stride_tricks.sliding_window_view(pad, 2 * k + 1), 1)
            xm = (np.log10(v + 1e-9) - act[1]) / act[2]
            if len(act) > 3: xm = np.maximum(xm, (e - act[3]) / sil_w)      # a held vowel is quiet for the model too, but loud
            x = np.minimum(x, xm)
        sp = -np.log1p(np.exp(-x)); si = -np.log1p(np.exp(x)) - sil_pen
    else:
        sp = np.zeros(Gn); si = np.full(Gn, -1e9)
    # states: sil0, then per token: tok (and an optional sil after the last token of a word)
    ids = np.array([t for t, _ in toks]); K = len(ids)
    E = temp * np.maximum(nb[:, ids], -12.0) + sp[:, None] + blank_w * L[:, :1]       # [G, K]
    wend = np.array([i == K - 1 or phones[toks[i][1]][1] != phones[toks[i + 1][1]][1] for i in range(K)])
    S = 2 * K + 1                                    # even = optional silence slot, odd = token
    em = np.full((Gn, S), -1e9, np.float32)
    em[:, 1::2] = E
    em[:, 0] = si
    for i in range(K):
        if wend[i]: em[:, 2 * i + 2] = si
    NEG = -1e18
    d = np.full(S, NEG); d[0] = em[0, 0]; d[1] = em[0, 1]
    bp = np.zeros((Gn, S), np.int8)
    for g in range(1, Gn):
        stay = d
        p1 = np.concatenate([[NEG], d[:-1]])
        p2 = np.concatenate([[NEG, NEG], d[:-2]]); p2[0::2] = NEG      # skip an (optional) silence slot: token -> token
        cand = np.stack([stay, p1, p2]); b = cand.argmax(0)
        d = cand[b, np.arange(S)] + em[g]; bp[g] = b
    s = S - 1 if d[S - 1] >= d[S - 2] else S - 2
    path = np.empty(Gn, int)
    for g in range(Gn - 1, -1, -1):
        path[g] = s; s -= int(bp[g, s])
    edge = lambda g: t0 + step * (g - 0.5)             # boundary between grid steps g-1 and g
    tok_span = {}
    for i in range(K):
        w = np.flatnonzero(path == 2 * i + 1)
        tok_span[i] = (edge(w[0]), edge(w[-1] + 1)) if len(w) else None
    ph = []
    for pi, (ipa, wi, si) in enumerate(phones):
        sp_ = [tok_span[i] for i in range(K) if toks[i][1] == pi and tok_span[i]]
        ph.append((sp_[0][0], sp_[-1][1], ipa, wi, si) if sp_ else None)
    return ph, words

def words_of(ph, words):
    out = []
    for wi, w in enumerate(words):
        p = [x for x in ph if x and x[3] == wi]
        out.append((p[0][0], p[-1][1], w) if p else None)
    return out
