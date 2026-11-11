# #1239 v3 — Codex가 128로 줄여 저장한 것 → 로그의 generated_images 원본(1254)을 raw/로 되찾기
import re, shutil, pathlib
from PIL import Image
D = pathlib.Path(__file__).parent
PAT = re.compile(r"(C:\\\\Users\\\\FORYOUCOM\\\\\.codex\\\\generated_images\\\\[^'\"]+?\.png)")
for raw in sorted((D / "raw").glob("C_*.png")):
    job = raw.stem
    if Image.open(raw).size[0] >= 1000:
        print(job, "already full"); continue
    hits = []
    for log in sorted((D / "out" / job).glob("log*.txt")):
        hits += PAT.findall(log.read_text(encoding="utf-8", errors="replace"))
    hits = [h.replace("\\\\", "\\") for h in hits]
    hits = [h for h in dict.fromkeys(hits) if pathlib.Path(h).exists()]
    if len(hits) != 1:
        print(job, "AMBIGUOUS/NONE", hits); continue
    src = pathlib.Path(hits[0])
    sz = Image.open(src).size
    small = Image.open(raw).convert("RGB")
    big = Image.open(src).convert("RGB").resize(small.size, Image.LANCZOS)
    diff = sum(abs(a - b) for p, q in zip(small.getdata(), big.getdata()) for a, b in zip(p, q)) / (128 * 128 * 3)
    raw.rename(D / "raw" / "v3_alt" / f"{job}_codex128.png")
    shutil.copyfile(src, raw)
    print(job, sz, f"diff {diff:.1f}", src.name)
