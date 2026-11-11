# #1239 반입 — exports/<채택>_<id>_128.png 바이트 그대로 → 게임 assets/sprites/ui/icons_a/skills/<id>.png
# + data/skills/gwisae/<id>.tres 의 아이콘 ext_resource 경로 교체 + adopted.json(SHA)
import sys, json, re, shutil, hashlib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from order import TREES
D = pathlib.Path(__file__).parent
G = pathlib.Path(r"C:/workspace/joseon/.claude/worktrees/1239-gwisae-icons-a7f726")
ICON = G / "assets/sprites/ui/icons_a/skills"
out = {}
for _, js in TREES:
    for j in js:
        sid = j[2:]
        src = D / "exports" / f"{j}_128.png"
        dst = ICON / f"{sid}.png"
        shutil.copyfile(src, dst)
        h = hashlib.sha256(dst.read_bytes()).hexdigest()
        assert h == hashlib.sha256(src.read_bytes()).hexdigest()
        tres = G / "data/skills/gwisae" / f"{sid}.tres"
        t = tres.read_text(encoding="utf-8")
        t2, n = re.subn(r'(\[ext_resource type="Texture2D" path=")res://assets/sprites/ui/icons_a/skills/[a-z_]+\.png(" id="2_icon"\])',
                        r'\g<1>res://assets/sprites/ui/icons_a/skills/' + sid + r'.png\g<2>', t)
        assert n == 1, sid
        tres.write_text(t2, encoding="utf-8", newline="\n")
        out[sid] = {"pick": j[0], "sha256": h}
(D / "adopted.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "icons")
for k, v in out.items():
    print(f'\t"{k}": "{v["sha256"]}",')
