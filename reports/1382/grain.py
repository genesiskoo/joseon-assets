# -*- coding: utf-8 -*-
"""땅·소품 텍스처를 화면 화소 밀도로 줄였을 때 이웃 화소 대비(잔 결) — 밉맵이 있을 때(면적 평균)와 없을 때(점 표본)."""
import sys, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
R = "C:/workspace/joseon/assets/"
PPU = {"720p": 65.45, "1080p": 98.18, "1440p": 130.9}
PITCH = 0.5774  # sin(35.264°) — 땅 판은 화면 세로로 이만큼 눌린다

def lum(im):
    a = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)   # 선형
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def contrast(L):
    m = float(L.mean())
    dx = np.abs(L[:, 1:] - L[:, :-1]).mean()
    dy = np.abs(L[1:, :] - L[:-1, :]).mean()
    return 100.0 * 0.5 * (dx + dy) / m   # 이웃 화소 평균 차 ÷ 평균 밝기 (%)

def at_screen(L, units, ppu, ground=True):
    h, w = L.shape
    tw = max(2, int(round(units * ppu)))
    th = max(2, int(round(units * ppu * (PITCH if ground else 1.0))))
    im = Image.fromarray(L)
    box = np.asarray(im.resize((tw, th), Image.BOX), dtype=np.float32)        # 밉맵·이방성 = 면적 평균에 가깝다
    near = np.asarray(im.resize((tw, th), Image.NEAREST), dtype=np.float32)   # 밉맵 없음 = 점 표본에 가깝다(쌍선형 2×2)
    return contrast(box), contrast(near), w / tw, h / th

print("| 텍스처 | 한 장이 덮는 유닛 | 해상도 | 화면 | 가로·세로 줄임 배수 | 이웃 화소 대비 — 밉 있음 | 밉 없음(점 표본) |")
print("|---|---:|---:|---|---|---:|---:|")
items = [
    ("textures/ground/ground_grass.png", 4.4, True), ("textures/ground/ground_grass.png", 9.7, True),
    ("textures/ground/ground_road.png", 4.4, True), ("textures/ground/ground_packed.png", 4.4, True), ("textures/ground/ground_damp.png", 4.4, True),
    ("textures/leaves/leaf_street_tile.png", 2.6, True),
    ("textures/dungeon_floor/cave_wet_floor.jpg", 2.5, True), ("textures/dungeon_floor/stone_large.png", 2.5, True),
    ("textures/stone/fort_ashlar.png", 2.0, False), ("textures/stone/granite.png", 3.0, False),
]
for path, units, ground in items:
    L = lum(Image.open(R + path))
    for k, ppu in PPU.items():
        c1, c2, fx, fy = at_screen(L, units, ppu, ground)
        print("| %s | %.1f | %d | %s | %.1f × %.1f | %.1f%% | %.1f%% |" % (path.split("/")[-1], units, L.shape[1], k, fx, fy, c1, c2))
