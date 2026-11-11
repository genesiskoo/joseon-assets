# #1239 v3 — 덜미 잡기·마지막 마당에 火 글자가 딸려 옴 → 글자 금지로 두 지시문만 다시
import pathlib, sys
D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))
p = D / "slots3.py"
t = p.read_text(encoding="utf-8")
t = t.replace("a small vivid vermilion seal mark above its head, Gwisae",
              "a small plain vivid vermilion round seal dot (a blank red circle, no character) above its head, Gwisae")
t = t.replace("the black nojang mask small at the bottom centre.\"),",
              "the black nojang mask small at the bottom centre. NO red glyph, NO Chinese character anywhere.\"),")
p.write_text(t, encoding="utf-8")
import slots3
NO = "\nAbsolutely no written characters, letters or glyphs anywhere in the image; do NOT copy the red character from the fire talisman of image 5."
for sid in ["gw_nape", "gw_finale"]:
    (D / "prompts" / f"C_{sid}.txt").write_text(slots3.prompt(sid) + NO, encoding="utf-8")
    print(sid, "blank red circle" in slots3.prompt(sid) or "NO red glyph" in slots3.prompt(sid))
