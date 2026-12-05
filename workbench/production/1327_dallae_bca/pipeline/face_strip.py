"""루프 webp → 얼굴만 크게 띠 — 인자: <webp> <out.jpg> <프레임 번호들 ,>. 눈 뜸·감김 검수용."""
import sys
from PIL import Image, ImageSequence, ImageDraw
src, out = sys.argv[1], sys.argv[2]
fr = [f.convert("RGB").copy() for f in ImageSequence.Iterator(Image.open(src))]
idx = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(0, len(fr), 8))
w, h = fr[0].size
box = (int(w * 0.33), int(h * 0.03), int(w * 0.67), int(h * 0.20))
cw, ch = box[2] - box[0], box[3] - box[1]
cols = (len(idx) + 1) // 2
s = 1280 / (cw * cols)
tw, th = round(cw * s), round(ch * s)
sheet = Image.new("RGB", (tw * cols, th * 2))
d = ImageDraw.Draw(sheet)
for k, i in enumerate(idx):
    x, y = (k % cols) * tw, (k // cols) * th
    sheet.paste(fr[i].crop(box).resize((tw, th), Image.LANCZOS), (x, y))
    d.text((x + 6, y + 4), str(i), fill=(255, 255, 0))
sheet.save(out, quality=88)
print(out, sheet.size, len(fr))
