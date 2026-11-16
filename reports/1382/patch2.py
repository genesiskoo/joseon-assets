# -*- coding: utf-8 -*-
import io
p = "build_report.py"
s = io.open(p, encoding="utf-8").read()
rep = [
 ("[확인 — 설정 파일 · 화면에서 밉 유무를 직접 찍어 보진 않음]", "[확인 — 임포트 설정 파일 값 / 「에디터가 본 적 있나」는 Godot 3D 감지(`detect_3d`) 동작으로 본 추정 · 화면에서 밉 유무를 직접 찍어 보진 않음]"),
 ("4. **들판 땅은 화소 단위 대비가 던전 돌의 3~8배다.**", "4. **들판 땅은 화소 단위 대비가 던전 돌 바닥의 2.5~4배다(젖은 굴 바닥의 2배).**"),
]
for a, b in rep:
    assert a in s, a[:40]
    s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
