import sys
from PIL import Image, ImageSequence
src, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
fr = [f.convert("RGB").copy() for f in ImageSequence.Iterator(Image.open(src))]
print(len(fr), fr[0].size)
idx = [round(i * len(fr) / n) for i in range(n)]
w, h = fr[0].size
s = 300 / h
tw = round(w * s)
sheet = Image.new("RGB", (tw * n, 300))
for k, i in enumerate(idx):
    sheet.paste(fr[i].resize((tw, 300), Image.LANCZOS), (k * tw, 0))
sheet.save(out, quality=85)
