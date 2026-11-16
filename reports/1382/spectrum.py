"""화면 결 분석 — 밝기의 크기별(띠) 대비. 모든 그림을 높이 720으로 맞추고 JPEG q85를 한 번 거쳐(압축 조건 맞춤) 가운데만 본다.
띠 n = 가우스 흐림 σ=2^(n-1) 과 σ=2^n 의 차 (띠1 ≈ 1~2화소 결 … 띠6 ≈ 32~64화소 덩어리). 값 = 띠 RMS ÷ 평균 밝기 × 100."""
import io, sys
import numpy as np
from PIL import Image, ImageFilter

FILES = [
    ("ours PD 스샷(11-16)", r"C:/Users/FORYOU~1/AppData/Local/Temp/claude/16346dedfc0e5bd8/310a021f-f7c8-4e16-9bb9-c270919a735b/images/1.webp"),
    ("ours 전(재현)", r"C:/Users/FORYOUCOM/AppData/Roaming/Godot/app_userdata/Joseon Hunters/wt/1367-shimmer/e2e/render_lab/giant__pine_far-bump_old__on.png"),
    ("ours 후", r"C:/Users/FORYOUCOM/AppData/Roaming/Godot/app_userdata/Joseon Hunters/wt/1367-shimmer/e2e/render_lab/giant__ko_water__off.png"),
    ("D2R blood moor", r"D:/joseon_archive/2026-10-11/tmp/ref_d2r/04_a1_blood_moor.jpg"),
    ("D2R stony field", r"D:/joseon_archive/2026-10-11/tmp/ref_d2r/05_a1_stony_field.jpg"),
    ("D2R graveyard", r"D:/joseon_archive/2026-10-11/tmp/ref_d2r/03_a1_graveyard.jpg"),
    ("D2R rogue camp", r"D:/joseon_archive/2026-10-11/tmp/ref_d2r/01_a1_rogue_camp.jpg"),
]


def prep(path):
    im = Image.open(path).convert("RGB")
    src = im.size
    h = 720
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    im = Image.open(io.BytesIO(buf.getvalue())).convert("L")
    w = im.width
    return im.crop((round(w * 0.1), round(h * 0.08), round(w * 0.9), round(h * 0.72))), src


def blur(im, s):
    return np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=np.float32) / 255.0


print("%-22s %-11s %6s %6s | %s | %s" % ("그림", "원본 크기", "평균", "어둠%", "띠1    띠2    띠3    띠4    띠5    띠6", "잔결몫 (띠1+2)/(전체)"))
for name, path in FILES:
    try:
        im, src = prep(path)
    except Exception as e:
        print(name, "읽기 실패", e)
        continue
    base = np.asarray(im, dtype=np.float32) / 255.0
    mean = float(base.mean())
    dark = float((base < 0.08).mean() * 100)
    prev = base
    bands = []
    for n in range(1, 7):
        cur = blur(im, 2 ** (n - 1))
        bands.append(float(np.sqrt(((prev - cur) ** 2).mean())) / max(mean, 1e-3) * 100)
        prev = cur
    fine = (bands[0] ** 2 + bands[1] ** 2) / sum(b * b for b in bands)
    print("%-22s %-11s %6.3f %6.1f | %s | %.2f" % (name, "%dx%d" % src, mean, dark, " ".join("%6.2f" % b for b in bands), fine))
