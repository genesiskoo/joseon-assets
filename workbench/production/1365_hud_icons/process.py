# -*- coding: utf-8 -*-
"""#1365 의뢰·지도 단추 그림: 알파 가장자리 색 번짐(크로마 찌꺼기) 걷기 → 알파 경계로 자르기 → 128 정사각(LANCZOS). 다시 칠하지 않는다."""
import hashlib, json, sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageChops

src_dir = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
report = {}
for name in ["quest", "map"]:
    raw_path = src_dir / f"{name}_raw.png"
    im = Image.open(raw_path).convert("RGBA")
    r, g, b, a = im.split()
    # 가장자리 2px 안쪽으로 알파를 깎아(5×5 최소) 테두리의 빨강·노랑 찌꺼기를 걷고, 1px 흐려 계단을 누른다
    a2 = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
    a2 = ImageChops.darker(a, a2)
    im.putalpha(a2)
    bbox = a2.point(lambda v: 255 if v >= 24 else 0).getbbox()
    crop = im.crop(bbox)
    side = max(crop.size)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(crop, ((side - crop.size[0]) // 2, (side - crop.size[1]) // 2))
    game = canvas.resize((128, 128), Image.LANCZOS)
    out = out_dir / f"{name}.png"
    game.save(out, "PNG", optimize=True)
    report[name] = {"raw_sha256": hashlib.sha256(raw_path.read_bytes()).hexdigest(), "raw_size": list(Image.open(raw_path).size),
                    "crop_bbox": list(bbox), "game": str(out), "game_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                    "game_alpha_extrema": list(game.getchannel("A").getextrema())}
print(json.dumps(report, ensure_ascii=False, indent=1))
