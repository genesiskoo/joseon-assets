# #1239 v3 — 34px 가독성 검사: 대비(std)·밝은 화소% + 작은 칸 비교판(그대로 · 40% 흐림)
# 사용: python gate.py <판 이름> <job...>
import sys, pathlib
from PIL import Image, ImageStat, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pack
D = pathlib.Path(__file__).parent
OLD = pack.OLD
BG = (20, 18, 16)
STD_MIN, BRIGHT_MIN = 42.0, 5.0   # 도호 평균 = std 48 · 밝은 8%

def metric(im):
    g = im.convert("L").resize((34, 34), Image.LANCZOS)
    px = g.tobytes()
    return sum(px) / len(px), ImageStat.Stat(g).stddev[0], sum(1 for v in px if v > 150) / len(px) * 100

def col(im, label):
    W = 128
    c = Image.new("RGB", (W + 8, W + 8 + 50 + 34), BG)
    c.paste(im.convert("RGB").resize((W, W), Image.LANCZOS), (4, 4))
    s = im.convert("RGB").resize((34, 34), Image.LANCZOS)
    c.paste(pack.cell(im), (8, W + 12))
    c.paste(Image.blend(Image.new("RGB", (34, 34), (58, 44, 30)), s, 0.4), (60, W + 15))
    ImageDraw.Draw(c).text((4, W + 58), label, font=pack.FONT, fill=(225, 215, 195))
    return c

if __name__ == "__main__":
    name, jobs = sys.argv[1], sys.argv[2:]
    cols, bad = [], []
    for n in ["slash", "first_cut", "thrust"]:
        cols.append(col(Image.open(OLD / f"{n}.png"), f"도호 {n}"))
    for j in jobs:
        im = pack.square(Image.open(pack.RAW / f"{j}.png").convert("RGB"))
        mean, std, br = metric(im)
        ok = std >= STD_MIN and br >= BRIGHT_MIN
        if not ok: bad.append(j)
        print(f"{j:24s} mean {mean:5.1f} std {std:5.1f} bright% {br:5.1f} {'OK' if ok else 'LOW'}")
        cols.append(col(im, f"{j[5:]} {std:.0f}/{br:.0f}%"))
    per = 8
    rows = [cols[i:i + per] for i in range(0, len(cols), per)]
    tw, th = cols[0].size
    sh = Image.new("RGB", (per * tw, len(rows) * th), (0, 0, 0))
    for r, row in enumerate(rows):
        for i, c in enumerate(row):
            sh.paste(c, (i * tw, r * th))
    sh.save(D / f"{name}.jpg", quality=88)
    print(D / f"{name}.jpg", "LOW:", " ".join(bad) or "-")
