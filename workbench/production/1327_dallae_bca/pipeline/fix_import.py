"""시트 .import 를 초상 규격(VRAM 압축 BC7 고품질 · 밉맵 없음)으로 — 값만 고치고 Godot 이 다시 import 하게 둔다."""
import sys
from pathlib import Path
for a in sys.argv[1:]:
    p = Path(a)
    s = p.read_text(encoding="utf-8")
    for old, new in (("compress/mode=0", "compress/mode=2"), ("compress/high_quality=false", "compress/high_quality=true"),
                     ("detect_3d/compress_to=1", "detect_3d/compress_to=0")):
        assert old in s or new in s, (a, old)
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")
    print("ok", p.name)
