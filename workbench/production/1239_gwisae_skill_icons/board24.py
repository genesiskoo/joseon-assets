import sys, json, pathlib
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pack
from order import TREES
D = pathlib.Path(__file__).parent
name = sys.argv[1] if len(sys.argv) > 1 else "board24"
jobs = [j for _, js in TREES for j in js]
man = D / "outputs.json"
data = json.loads(man.read_text(encoding="utf-8")) if man.exists() else {}
for j in jobs: data[j] = pack.export(j)
man.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
TW = 160
rows = []
for tname, js in TREES:
    r = Image.new("RGB", (TW * 8, 212 + 24), (10, 10, 10))
    ImageDraw.Draw(r).text((6, 3), tname, font=pack.FONT, fill=(230, 190, 120))
    for i, j in enumerate(js):
        im = pack.square(Image.open(pack.RAW / f"{j}.png").convert("RGBA")).resize((128, 128), Image.LANCZOS)
        r.paste(pack.tile(im, f"{j[0]} {pack.NAMES.get(j[2:], j)}", w=TW), (i * TW, 24))
    rows.append(r)
sh = Image.new("RGB", (TW * 8, sum(x.height for x in rows)), (0, 0, 0))
y = 0
for r in rows: sh.paste(r, (0, y)); y += r.height
sh.save(D / f"{name}.jpg", quality=86)
print(D / f"{name}.jpg")
