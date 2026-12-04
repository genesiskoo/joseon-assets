"""#1327~#1329 키아트(2:3 1024×1536) → 9:16 1520×2688. 인물 높이 0.05~0.95(폭이 먼저 차면 폭 여백 30px), 발 = 0.95 바닥선.
빈 자리는 인물 없는 종이 띠를 거울로 이어 붙인다(#1326 fit916 그대로 · 인물 틀은 자동으로 잰다).
사용: python fit916.py <src> <out> [thr]"""
import sys
from PIL import Image
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
SRC, OUT = sys.argv[1], sys.argv[2]
THR = float(sys.argv[3]) if len(sys.argv) > 3 else 90
W, H = 1520, 2688
im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float32)
h, w, _ = a.shape
bg = np.median(np.concatenate([a[:24].reshape(-1, 3), a[:, :24].reshape(-1, 3), a[:, -24:].reshape(-1, 3)]), axis=0)
m = np.abs(a - bg).sum(axis=2) > THR
rows = np.where(m.sum(axis=1) > 3)[0]
cols = np.where(m.sum(axis=0) > 3)[0]
y0, y1, x0, x1 = rows.min(), rows.max(), cols.min(), cols.max()
print("bg", bg.round(), "fig x", x0, x1, "y", y0, y1, "ratio w/h", round((x1 - x0) / (y1 - y0), 3))
S = min(0.90 * H / (y1 - y0), (W - 60) / (x1 - x0))
S = max(S, W / w + 0.001)
sw, sh = round(w * S), round(h * S)
big = np.asarray(im.resize((sw, sh), Image.LANCZOS))
ox = round(W / 2 - (x0 + x1) / 2 * S)
ox = min(0, max(W - sw, ox))
oy = round(0.95 * H - y1 * S)
band = big[:, -ox:-ox + W]
canvas = np.zeros((H, W, 3), np.uint8)
yt, yb = max(oy, 0), min(oy + sh, H)
canvas[yt:yb] = band[yt - oy:yb - oy]


def strip_fill(strip, n):
    out, flip = [], False
    while sum(s.shape[0] for s in out) < n:
        out.append(strip[::-1] if flip else strip); flip = not flip
    return np.concatenate(out)[:n]


top_free = max(int(y0 * S) - 8, 8)          # 머리 위 빈 종이 줄 수(확대 뒤)
bot_free = max(sh - int(y1 * S) - 8, 8)
if yt > 0:
    fill = strip_fill(band[:min(40, top_free)][::-1], yt)
    canvas[:yt] = fill[::-1]
if yb < H:
    canvas[yb:] = strip_fill(band[-min(30, bot_free):][::-1], H - yb)
Image.fromarray(canvas).save(OUT)
print("scale", round(S, 3), "offset", ox, oy, "| fig x", round((x0 * S + ox) / W, 3), round((x1 * S + ox) / W, 3),
      "y", round((y0 * S + oy) / H, 3), round((y1 * S + oy) / H, 3), "| 채움 위", yt, "아래", H - yb)
