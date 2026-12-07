import numpy as np, torch, torch.nn as nn
NCH = 35; HALF = 32

class Refiner(nn.Module):
    def __init__(self, ch=None, emb=16, vocab=127):
        import os; ch = ch or int(os.environ.get('CH', '64'))
        super().__init__()
        self.emb_l = nn.Embedding(vocab, emb); self.emb_r = nn.Embedding(vocab, emb); self.side = nn.Embedding(2, emb)
        self.inp = nn.Conv1d(NCH, ch, 5, padding=2); self.cond = nn.Linear(3 * emb, ch)
        self.c1 = nn.Conv1d(ch, ch, 5, padding=4, dilation=2); self.c2 = nn.Conv1d(ch, ch, 5, padding=2)
        self.c3 = nn.Conv1d(ch, ch, 5, padding=4, dilation=2); self.out = nn.Conv1d(ch, 1, 1)
    def forward(self, x, ids):                     # x [B, T, NCH], ids [B, 3]
        e = self.cond(torch.cat([self.emb_l(ids[:, 0]), self.emb_r(ids[:, 1]), self.side(ids[:, 2])], 1))
        h = torch.relu(self.inp(x.transpose(1, 2)) + e[:, :, None])
        h = h + torch.relu(self.c1(h)); h = h + torch.relu(self.c2(h)); h = h + torch.relu(self.c3(h))
        return self.out(h)[:, 0]                   # [B, T] logits over positions

def position(logits):
    p = torch.softmax(logits, 1); T = logits.shape[1]
    k = p.argmax(1)
    # mean of the distribution near its mode (sub-step precision without being pulled by far-away mass)
    idx = torch.arange(T, device=logits.device)[None]
    m = (idx - k[:, None]).abs() <= 3
    return (p * m * idx).sum(1) / (p * m).sum(1)
