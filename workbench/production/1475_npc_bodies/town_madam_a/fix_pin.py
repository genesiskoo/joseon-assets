"""fix_pin — 안주인(town_madam) 비녀 고침 (#1475).
Tripo 가 비녀를 쪽 뒤로 뻗은 납작한 주걱 두 장(V자)으로 만들었다 → 게임 각도(위에서 내려봄)에선 토끼 귀로 보인다.
주걱 조각(따로 떨어진 은색 납작 섬)을 지우고, 쪽을 가로지르는 가는 비녀 막대(+ 한쪽 머리)를 더한다.
클립·스킨·그림은 건드리지 않는다 — 고친 쉼 자세 메시를 클립 없는 GLB 로 내보내 decimate_swap.swap 으로 원본에 끼운다.

    blender --background --factory-startup --python fix_pin.py -- <원본 anim5.glb> <결과.glb> <joseon/tools/blender 경로> [y=0.045] [z=0.876]
"""
import bpy, bmesh, sys, os, math, tempfile, shutil
import numpy as np
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
src, out, tooldir = a[0], a[1], a[2]
YC = float(a[3]) if len(a) > 3 else 0.045
ZC = float(a[4]) if len(a) > 4 else 0.876
sys.path.insert(0, tooldir)
import decimate_swap as DS

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ob = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
img = next(i for i in bpy.data.images if i.size[0] > 8)
W, H = img.size
px = np.empty(W * H * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)[:, :, :3]

bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
uvl = bm.loops.layers.uv.active
dl = bm.verts.layers.deform.verify()
n_tri0 = sum(len(f.verts) - 2 for f in bm.faces)

# 1) 섬 나누기 → 주걱 = 머리 높이 · 납작(z 두께 < 0.025) · 뒤로 뻗음(y > 0.10) · 은색(밝기 > 0.45)
seen = set(); isl = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; comp = []; seen.add(v.index)
    while st:
        p = st.pop(); comp.append(p)
        for e in p.link_edges:
            q = e.other_vert(p)
            if q.index not in seen: seen.add(q.index); st.append(q)
    isl.append(comp)
def tex(uv):
    return px[min(H - 1, max(0, int(uv.y % 1.0 * H))), min(W - 1, max(0, int(uv.x % 1.0 * W)))]
paddle = []
for c in isl:
    zs = [v.co.z for v in c]; ys = [v.co.y for v in c]
    if min(zs) < 0.85 or max(zs) - min(zs) > 0.025 or max(ys) < 0.10: continue
    col = np.mean([tex(l[uvl].uv) for v in c for l in v.link_loops], axis=0)
    if col.mean() < 0.45: continue
    paddle.append(c)
pv = [v for c in paddle for v in c]
pf = {f for v in pv for f in v.link_faces}
print("PADDLE 섬 %d · 정점 %d · 면 %d · x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]" % (len(paddle), len(pv), len(pf),
      min(v.co.x for v in pv), max(v.co.x for v in pv), min(v.co.y for v in pv), max(v.co.y for v in pv), min(v.co.z for v in pv), max(v.co.z for v in pv)))
if not (4 <= len(paddle) <= 8 and 200 <= len(pv) <= 350):
    raise SystemExit("주걱 조각 수가 예상(섬 6 · 정점 276)과 다르다 — 멈춤")

# 2) 은색 텍스처 자리 — 주걱 면 가운데 주변이 가장 고른 곳
best = None
for f in pf:
    c = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    x, y = int(c.x % 1.0 * W), int(c.y % 1.0 * H)
    r = 20  # ±20px (4096 기준 · 1024 로 줄이면 ±5px)
    if x < r or y < r or x >= W - r or y >= H - r: continue
    pat = px[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3)
    sd = float(pat.std(axis=0).max()); mean = pat.mean(axis=0)
    if mean.mean() < 0.55: continue
    if best is None or sd < best[0]: best = (sd, c.copy(), mean)
print("SILVER uv (%.4f, %.4f) · 색 %s · 고르기 %.4f" % (best[1].x, best[1].y, np.round(best[2], 3).tolist(), best[0]))
uvc = best[1]

# 3) 쪽 자리 재기 (주걱 뺀 머리털, 비녀 높이 띠)
pset = {v.index for v in pv}
slab = [v for v in bm.verts if v.index not in pset and abs(v.co.z - ZC) < 0.010 and v.co.y > 0.03 and abs(v.co.x) < 0.09]
y_back = max(v.co.y for v in slab if abs(v.co.x) < 0.03)
yc = YC
row = [v for v in slab if abs(v.co.y - yc) < 0.008]
print("BUN 뒤면 y %.3f · 막대 y %.3f z %.3f · 그 깊이의 머리 폭 x[%.3f,%.3f]" % (y_back, yc, ZC, min(v.co.x for v in row), max(v.co.x for v in row)))
# 막대 무게 = 막대 가운데 가까운 쪽 머리털의 평균(막대 전체에 같은 값 — 한 덩이로 움직인다)
near = sorted(slab, key=lambda v: (v.co - Vector((0, yc, ZC))).length)[:24]
acc = {}
for v in near:
    for g, w in v[dl].items(): acc[g] = acc.get(g, 0.0) + w
top = sorted(acc.items(), key=lambda t: -t[1])[:2]
tot = sum(w for _, w in top)
wts = {g: w / tot for g, w in top}
print("WEIGHT", {ob.vertex_groups[g].name: round(w, 3) for g, w in wts.items()})

# 4) 주걱 지우기
bmesh.ops.delete(bm, geom=pv, context="VERTS")

# 4b) 주걱 뿌리 = 쪽 가운데 매듭 섬에 붙은 뾰족한 은색 끝(y > 0.062) → 매듭 안으로 눌러 넣고(구멍을 안 낸다) 은색 면은 머리털 색 자리로
Y_FLAT = 0.062
def fcol(f):
    c = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    return np.mean([tex(c)] + [tex((l[uvl].uv + c) / 2) for l in f.loops], axis=0)
dark = None
for f in bm.faces:
    c3 = f.calc_center_median()
    if not (0.88 < c3.z < 0.95 and c3.y > 0.02): continue
    c = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    x, y = int(c.x % 1.0 * W), int(c.y % 1.0 * H); r = 20
    if x < r or y < r or x >= W - r or y >= H - r: continue
    pat = px[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3)
    if pat.mean() > 0.24 or pat.mean() < 0.15: continue   # 머리털 빛(0.2쯤) — 그림 바깥 검정은 뺀다
    sd = float(pat.std(axis=0).max())
    if dark is None or sd < dark[0]: dark = (sd, c.copy(), pat.mean(axis=0))
print("HAIR uv (%.4f, %.4f) · 색 %s · 고르기 %.4f" % (dark[1].x, dark[1].y, np.round(dark[2], 3).tolist(), dark[0]))
n_sq = 0
for v in bm.verts:
    if v.co.y > Y_FLAT and abs(v.co.x) < 0.03 and 0.862 < v.co.z < 0.895:
        v.co.y = Y_FLAT + (v.co.y - Y_FLAT) * 0.2; n_sq += 1
n_re = 0
for f in bm.faces:
    c3 = f.calc_center_median()
    if not (c3.y > 0.050 and abs(c3.x) < 0.03 and 0.862 < c3.z < 0.895): continue
    col = fcol(f)
    if col.mean() > 0.40 and abs(float(col[0]) - float(col[1])) < 0.07:   # 은빛(살색·저고리색 아님)
        for l in f.loops:
            l[uvl].uv = dark[1] + Vector(((l.vert.co.x) * 0.05, (l.vert.co.z - ZC) * 0.05))
        n_re += 1
print("ROOT 눌러 넣은 정점 %d · 머리털 색으로 바꾼 면 %d" % (n_sq, n_re))

# 5) 비녀 = 가는 막대(8각 · 끝으로 갈수록 가늘게) + 한쪽 머리(길쭉한 구슬)
X0, X1 = -0.072, 0.060      # 막대 끝(가는 쪽) ~ 머리 쪽
R_TIP, R_HEAD, R_KNOB = 0.0040, 0.0055, 0.0105
rotx = Matrix.Rotation(math.radians(90), 4, "Y")           # 원기둥 축 Z → X
mid = Vector(((X0 + X1) / 2, yc, ZC))
for v in bm.verts: v.tag = True
r = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=8, radius1=R_TIP, radius2=R_HEAD, depth=X1 - X0,
                          matrix=Matrix.Translation(mid) @ rotx)
knob = Matrix.Translation(Vector((X1 + R_KNOB * 0.9, yc, ZC))) @ Matrix.Diagonal(Vector((1.35, 1.0, 1.0, 1.0)))
r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=R_KNOB, matrix=knob)
new = [v for v in bm.verts if not v.tag]
nf = {f for v in new for f in v.link_faces}
for v in new:
    v[dl].clear()
    for g, w in wts.items(): v[dl][g] = w
for f in nf:
    f.smooth = True; f.material_index = 0
    for l in f.loops:
        p = l.vert.co
        l[uvl].uv = uvc + Vector(((p.x - mid.x) / (X1 - X0) * 0.004, (p.z - ZC) / R_KNOB * 0.002))
bm.normal_update()
n_tri1 = sum(len(f.verts) - 2 for f in bm.faces)
print("ROD 정점 %d · 면 %d · x[%.3f,%.3f] · 삼각형 %d → %d" % (len(new), len(nf), min(v.co.x for v in new), max(v.co.x for v in new), n_tri0, n_tri1))
bm.to_mesh(ob.data); bm.free(); ob.data.update()

# 6) 클립 없는 GLB → 원본에 메시만 끼우기
js = DS.read_json(src)
has_tangent = any("TANGENT" in p["attributes"] for me in js.get("meshes", []) for p in me["primitives"])
tmp = tempfile.mkdtemp(prefix="fix_pin_")
try:
    dec = os.path.join(tmp, "mesh_only.glb")
    bpy.ops.export_scene.gltf(filepath=dec, export_format="GLB", export_apply=True, export_animations=False,
                              export_skins=True, export_morph=False, export_tangents=has_tangent)
    rep = DS.swap(src, dec, out, log=print)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("FIX_PIN_OK %s → %s (%d → %d tris)" % (src, out, rep["tris_before"], rep["tris_after"]))
