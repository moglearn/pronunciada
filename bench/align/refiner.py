import numpy as np, torch, torch.nn as nn
NCH = 35; HALF = 32

def token_features():
    """[tokens, K] articulatory description of every ZIPA token (the same for any language): blank, vowel with
    height / backness / rounding, consonant with manner, voicing, place group and sibilance, modifier."""
    from pronunciada import articulatory as A
    from pronunciada.acoustic import load_tokens
    T = load_tokens(); manners = sorted({v[1] for v in A._C.values()})
    H = ["close", "near-close", "close-mid", "mid", "open-mid", "near-open", "open"]; B = ["front", "near-front", "central", "near-back", "back"]
    G = {"bilabial": 0, "labiodental": 0, "labial-velar": 0, "labial-palatal": 0, "dental": 1, "alveolar": 1, "postalveolar": 1,
         "retroflex": 1, "alveolopalatal": 1, "postalveolar-velar": 1, "palatal": 2, "velar": 2, "uvular": 2}
    K = 6 + len(manners) + 2 + 4 + 1 + 2
    F = np.zeros((len(T), K), np.float32)
    for i, t in enumerate(T):
        if i < 4: F[i, 0] = 1
        elif t in A._V:
            h, b, r = A._V[t][:3]; F[i, 1] = 1; F[i, 2] = H.index(h) / 6 if h in H else 0.5
            F[i, 3] = B.index(b) / 4 if b in B else 0.5; F[i, 4] = float(bool(r))
        elif t in A._C:
            p, m, v = A._C[t][:3]; o = 6; F[i, 5] = 1; F[i, o + manners.index(m)] = 1; o += len(manners)
            F[i, o] = float(v == "voiced"); F[i, o + 1] = float(len(A._C[t]) > 3 and bool(A._C[t][3])); o += 2
            F[i, o + G.get(p, 3)] = 1; o += 4; F[i, o] = float(t in "szʃʒʂʐɕʑ")
        else: F[i, K - 2] = 1; F[i, K - 1] = float(t == "ʰ")
    return F

class Refiner(nn.Module):
    """cond "ids": the two phones at the edge by their token (what was trained first); "feat": by their articulatory
    features, so a token that was never in the training data is still described; "none": the side only."""
    def __init__(self, ch=None, emb=16, vocab=127, cond=None, nfeat=None, gap=None):
        import os; ch = ch or int(os.environ.get('CH', '64')); cond = cond or os.environ.get("COND", "ids")
        super().__init__(); self.mode = cond
        self.side = nn.Embedding(2, emb)
        if cond == "ids": self.emb_l = nn.Embedding(vocab, emb); self.emb_r = nn.Embedding(vocab, emb)
        if cond == "feat":
            F = token_features() if nfeat is None else np.zeros((vocab, nfeat), np.float32)
            self.register_buffer("feat", torch.from_numpy(F)); self.pl = nn.Linear(F.shape[1], emb); self.pr = nn.Linear(F.shape[1], emb)
        if gap or os.environ.get('GAP'): self.register_buffer('gap', torch.tensor(float(gap or os.environ['GAP'])))
        self.inp = nn.Conv1d(NCH, ch, 5, padding=2); self.cond = nn.Linear(3 * emb if cond != "none" else emb, ch)
        self.c1 = nn.Conv1d(ch, ch, 5, padding=4, dilation=2); self.c2 = nn.Conv1d(ch, ch, 5, padding=2)
        self.c3 = nn.Conv1d(ch, ch, 5, padding=4, dilation=2); self.out = nn.Conv1d(ch, 1, 1)
    def forward(self, x, ids):                     # x [B, T, NCH], ids [B, 3]
        sd = self.side(ids[:, 2])
        if self.mode == "ids": c = torch.cat([self.emb_l(ids[:, 0]), self.emb_r(ids[:, 1]), sd], 1)
        elif self.mode == "feat": c = torch.cat([torch.tanh(self.pl(self.feat[ids[:, 0]])), torch.tanh(self.pr(self.feat[ids[:, 1]])), sd], 1)
        else: c = sd
        e = self.cond(c)
        h = torch.relu(self.inp(x.transpose(1, 2)) + e[:, :, None])
        h = h + torch.relu(self.c1(h)); h = h + torch.relu(self.c2(h)); h = h + torch.relu(self.c3(h))
        return self.out(h)[:, 0]                   # [B, T] logits over positions

def from_state(sd):
    mode = "ids" if "emb_l.weight" in sd else ("feat" if "feat" in sd else "none")
    m = Refiner(ch=sd["inp.weight"].shape[0], cond=mode, nfeat=sd["feat"].shape[1] if mode == "feat" else None, gap=float(sd["gap"]) if "gap" in sd else None)
    m.load_state_dict(sd); return m.eval()

def position(logits):
    p = torch.softmax(logits, 1); T = logits.shape[1]
    k = p.argmax(1)
    # mean of the distribution near its mode (sub-step precision without being pulled by far-away mass)
    idx = torch.arange(T, device=logits.device)[None]
    m = (idx - k[:, None]).abs() <= 3
    return (p * m * idx).sum(1) / (p * m).sum(1)
