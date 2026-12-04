"""bust_rect = 첫 프레임 알파 머리 꼭대기 − 0.02 · 얼굴 띠 가운데 · 높이 0.44 · 폭 0.616 (portrait_def.gd 설명)."""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA"))[..., 3] > 128
h, w = a.shape
rows = np.where(a.any(axis=1))[0]
top = rows.min() / h
# 얼굴 띠 = 머리 꼭대기 ~ +0.12 구간의 알파 가로 가운데
band = a[rows.min():rows.min() + int(0.12 * h)]
cols = np.where(band.any(axis=0))[0]
cx = (cols.min() + cols.max()) / 2 / w
print("top", round(top, 3), "head cx", round(cx, 3), "bottom", round(rows.max() / h, 3))
print("bust_rect = Rect2(%.3f, %.3f, 0.616, 0.44)" % (cx - 0.308, max(top - 0.02, 0.0)))
