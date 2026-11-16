# -*- coding: utf-8 -*-
import sys, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
im = Image.open("C:/workspace/joseon/assets/textures/foliage/field_grass_atlas.png").convert("RGBA")
A = np.asarray(im)[..., 3]
N = A.shape[0] // 3
KINDS = {"억새 grass": (0, 0.95, (0.0488, 0.9492, 0.0234, 0.9766)), "짧은 풀 turf": (1, 0.30, (0.0234, 0.9766, 0.1074, 0.9766)), "갈대 reed": (2, 1.05, (0.0781, 0.9199, 0.0234, 0.9766))}
PPU = {"720p": 65.45, "1080p": 98.18, "1440p": 130.9}
print("| 종류 | 판 높이(유닛) | 그림 칸(px) | 1텍셀 = 유닛 | 잎 가닥 너비 중앙값(텍셀) | 가닥 너비 화면 화소 720p · 1080p · 1440p | 텍셀 ÷ 화소 720p · 1440p | 불투명 비 |")
print("|---|---:|---:|---:|---:|---|---|---:|")
for name, (row, h, (u0, u1, v0, v1)) in KINDS.items():
    runs = []
    cover = []
    for col in range(3):
        cell = A[row * N:(row + 1) * N, col * N:(col + 1) * N]
        x0, x1, y0, y1 = int(u0 * N), int(u1 * N), int(v0 * N), int(v1 * N)
        c = cell[y0:y1, x0:x1] > 127
        cover.append(c.mean())
        for y in range(0, c.shape[0], 2):
            line = c[y].astype(np.int8)
            d = np.diff(np.concatenate([[0], line, [0]]))
            s = np.where(d == 1)[0]; e = np.where(d == -1)[0]
            runs += list(e - s)
    runs = np.array(runs)
    unit_per_texel = h / ((v1 - v0) * N)
    med = float(np.median(runs))
    print("| %s | %.2f | %d | %.5f | %.0f (25%% %.0f · 75%% %.0f) | %s | %.1f · %.1f | %.0f%% |" % (
        name, h, N, unit_per_texel, med, np.percentile(runs, 25), np.percentile(runs, 75),
        " · ".join("%.2f" % (med * unit_per_texel * p) for p in PPU.values()),
        1.0 / (unit_per_texel * PPU["720p"]), 1.0 / (unit_per_texel * PPU["1440p"]), 100 * float(np.mean(cover))))
# 낙엽
im = Image.open("C:/workspace/joseon/assets/textures/leaves/leaf_street_atlas.png")
print("leaf atlas", im.size, "칸", im.size[0] // 4)
for L in (0.11, 0.17):
    print("잎 길이 %.2f 유닛 = %s 화소 · 텍셀÷화소(720p) %.1f" % (L, " · ".join("%.1f" % (L * p) for p in PPU.values()), (im.size[0] / 4) / (L * 65.45)))
