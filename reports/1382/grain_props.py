# -*- coding: utf-8 -*-
import sys, json, glob, os, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
from grain import lum, contrast
rows = {r["rel"]: r for r in json.load(open("merged.json", encoding="utf-8"))}
R = "C:/workspace/joseon/assets/models/"
print("| 모델 | 밉맵 | 화면 | 줄임 배수 | 이웃 화소 대비 — 밉 있을 때 | 지금(밉 없으면 점 표본) |")
print("|---|---|---|---:|---:|---:|")
for name in ("pine_straight", "pine_dead", "dead_tree", "boulders_a", "boulders_b", "rock_outcrop_far", "mound", "paddy_dike", "onggi_jar", "wood_crate", "fallen_rock_a", "stalagmite"):
    r = rows["props/%s.glb" % name]
    f = [p for p in glob.glob(R + "props/%s_*" % name) if p.endswith((".jpg", ".png")) and "orm" not in p and "normal" not in p]
    if not f:
        continue
    L = lum(Image.open(f[0]))
    for k in ("720p", "1440p"):
        x = r["x_" + k]
        if x <= 1.0:
            print("| %s | %s | %s | %.2f (확대) | — | — |" % (name, "꺼짐" if r["mip_off"] else "켬", k, x)); continue
        n = max(2, int(round(L.shape[0] / x)))
        im = Image.fromarray(L)
        box = contrast(np.asarray(im.resize((n, n), Image.BOX), dtype=np.float32))
        near = contrast(np.asarray(im.resize((n, n), Image.NEAREST), dtype=np.float32))
        print("| %s | %s | %s | %.2f | %.1f%% | %.1f%% |" % (name, "꺼짐" if r["mip_off"] else "켬", k, x, box, near if r["mip_off"] else box))
