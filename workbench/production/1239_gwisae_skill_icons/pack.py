# 후보 → 128/64/40 내보내기 + 비교판(jpg) — #1239 (1157 pack.py 결)
# 사용: python pack.py <판 이름> <job...>   (job = A_gw_xxx / B_gw_xxx)
import sys, json, hashlib, pathlib
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).parent
RAW, EXP = D / "raw", D / "exports"
EXP.mkdir(exist_ok=True)
OLD = pathlib.Path(r"C:/workspace/joseon/.claude/worktrees/1239-gwisae-icons-a7f726/assets/sprites/ui/icons_a/skills")
NEIGH = ["thrust", "shadow_blade", "scatter", "seal_array", "first_cut", "hide"]
try:
    FONT = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf", 15)
except Exception:
    FONT = ImageFont.load_default()
NAMES = json.loads((D / "names.json").read_text(encoding="utf-8")) if (D / "names.json").exists() else {}

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def square(im):
    w, h = im.size; s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))

def cell(im, size=40, inner=34):
    c = Image.new("RGB", (size, size), (58, 44, 30))  # 나무 틀 흉내
    d = ImageDraw.Draw(c); d.rectangle([0, 0, size - 1, size - 1], outline=(150, 118, 70))
    c.paste(im.convert("RGB").resize((inner, inner), Image.LANCZOS), ((size - inner) // 2, (size - inner) // 2))
    return c

def export(job):
    p = RAW / f"{job}.png"
    im = square(Image.open(p).convert("RGBA"))
    rec = {"raw": p.name, "raw_size": list(Image.open(p).size), "raw_sha256": sha(p)}
    for s in (128, 64, 40):
        q = EXP / f"{job}_{s}.png"
        im.resize((s, s), Image.LANCZOS).save(q)
        rec[f"e{s}"] = q.name; rec[f"e{s}_sha256"] = sha(q)
    return rec

def tile(img128, label, w=176):
    t = Image.new("RGB", (w, 128 + 8 + 48 + 26), (24, 22, 20))
    t.paste(img128.convert("RGB"), ((w - 128) // 2, 4))
    t.paste(cell(img128), ((w - 40) // 2, 140))
    ImageDraw.Draw(t).text((6, 186), label, font=FONT, fill=(225, 215, 195))
    return t

def board(jobs, name, cols=6):
    tiles = [tile(Image.open(OLD / f"{n}.png").convert("RGBA"), f"도호 · {n}") for n in NEIGH]
    for j in jobs:
        sid = j[2:]
        im = square(Image.open(RAW / f"{j}.png").convert("RGBA")).resize((128, 128), Image.LANCZOS)
        tiles.append(tile(im, f"귀새 {j[0]} · {NAMES.get(sid, sid)}"))
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sh = Image.new("RGB", (cols * tw, rows * th), (10, 10, 10))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * tw, (i // cols) * th))
    sh.save(D / f"{name}.jpg", quality=86)
    return D / f"{name}.jpg"

if __name__ == "__main__":
    name, jobs = sys.argv[1], sys.argv[2:]
    man = D / "outputs.json"
    data = json.loads(man.read_text(encoding="utf-8")) if man.exists() else {}
    for j in jobs: data[j] = export(j)
    man.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(board(jobs, name))
