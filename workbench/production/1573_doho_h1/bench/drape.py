"""#1573 Walk. Blender --background doho_h1.blend --python-exit-code 1 --python drape.py"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree

BASE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(BASE.parent / "scripts"))
from pigment import RECT

K = 1.7 / 1354
STEP = 1
# X는 월드 중심을 기준으로 고정하고, Z는 실제 키프레임의 골반 높이로 보정.
xs = [s * x for s in [-1, 1] for x in range(56, 258, STEP)]
ys = range(580, 821, STEP)
rig = bpy.data.objects["H1_Rig"]
body = bpy.data.objects["Doho_H1"]
rig.animation_data.action = bpy.data.actions["Walk"]
if hasattr(rig.animation_data, "action_slot") and rig.animation_data.action.slots:
    rig.animation_data.action_slot = rig.animation_data.action.slots[0]
scene = bpy.context.scene
rest_z = (rig.matrix_world @ rig.data.bones["Hips"].head_local).z
# 팔·손·소매가 일부를 가려도 천이 뚫린 곳을 놓치지 않도록 해당 면은 BVH에서 제외.
arms = {g.index for g in body.vertex_groups if g.name.startswith(("Upper.", "Fore.", "Hand.", "Sleeve."))}
remove = {v.index for v in body.data.vertices if sum(g.weight for g in v.groups if g.group in arms) > .5}
uv = body.data.uv_layers.active.data
polys, pants, cloth = [], [], []
left, top, width, height, _ = RECT["pant"]
for poly in body.data.polygons:
    if any(v in remove for v in poly.vertices):
        continue
    coords = [uv[i].uv for i in poly.loop_indices]
    u = 1024 * sum(t.x for t in coords) / len(coords)
    v = 1024 * (1 - sum(t.y for t in coords) / len(coords))
    pants.append(left <= u < left + width and top <= v < top + height)
    polys.append(tuple(poly.vertices))
    for pigment in ("navy", "panel"):
        a,b,w,h,_ = RECT[pigment]
        if a <= u < a+w and b <= v < b+h:
            cloth.append(tuple(poly.vertices))
assert any(pants) and not all(pants)
views = {"front": -1, "back": 1}
frames = []
bins = {k: Counter() for k in views}


def sample(bvh, outer, sign, drop, name, shift):
    overshoot = []
    zones = Counter()
    exposed, hits = [], 0
    direction = (0, -sign, 0)
    for y in ys:
        z = K * (1437 - y) - drop
        for x in xs:
            origin = (K*x, sign, z)
            hit, _, face, _ = bvh.ray_cast(origin, direction, 2.0)
            if face is None:
                continue
            hits += 1
            if pants[face]:
                exposed.append((x, y))
                across, _, index, _ = outer.ray_cast(origin, direction, 2.0)
                if index is not None and sign*across.y >= 0:
                    overshoot.append((sign*(hit.y-across.y)/K,x,y))
                zones[((x-shift)//20*20,y//20*20)] += 1
                bins[name][(x//20 * 20, y//20 * 20)] += 1
    assert hits, "교차 표본 없음"
    n = len(exposed)
    record = dict(visible=hits, exposed=n, covered=hits-n,
                  fail_pct=round(100*n/hits, 4), pass_pct=round(100*(hits-n)/hits, 4))
    record["same_side_outer_cloth"] = len(overshoot)
    record["hip_space_top_bins"] = [[int(x),int(y),count] for (x,y),count in zones.most_common(3)]
    if overshoot:
        depth, px, py = max(overshoot)
        record["max_gap_px_xy"] = [round(depth,3),px,py]
        record["mean_gap_px"] = round(sum(o[0] for o in overshoot)/len(overshoot),3)
    if n:
        xx, yy = zip(*exposed)
        record.update(x_range=[min(xx), max(xx)], y_range=[min(yy), max(yy)],
                      centroid_xy=[round(sum(xx)/n, 2), round(sum(yy)/n, 2)],
                      x_hip_range=[round(min(xx)-shift, 2), round(max(xx)-shift, 2)],
                      negative_x=sum(x < 0 for x in xx), positive_x=sum(x > 0 for x in xx))
    return record


for frame in range(1, 38):
    scene.frame_set(frame)
    deps = bpy.context.evaluated_depsgraph_get()
    hip = rig.matrix_world @ rig.pose.bones["Hips"].head
    drop = rest_z - hip.z
    model = body.evaluated_get(deps)
    mesh = model.to_mesh()
    assert len(mesh.vertices) == len(body.data.vertices)
    verts = [model.matrix_world @ v.co for v in mesh.vertices]
    model.to_mesh_clear()
    bvh = BVHTree.FromPolygons(verts, polys)
    outer = BVHTree.FromPolygons(verts, cloth)
    entry = dict(frame=frame, drop_px=round(drop/K, 3), hip_x_px=round(hip.x/K, 3))
    for name, sign in views.items():
        entry[name] = sample(bvh, outer, sign, drop, name, hip.x/K)
    frames.append(entry)
    print(frame, "front", entry["front"]["fail_pct"], "back", entry["back"]["fail_pct"])

summary = {}
for name in views:
    exposed = sum(f[name]["exposed"] for f in frames)
    hits = sum(f[name]["visible"] for f in frames)
    worst = max(frames, key=lambda f: f[name]["fail_pct"])
    summary[name] = dict(visible=hits, exposed=exposed, with_outer=sum(f[name]["same_side_outer_cloth"] for f in frames), fail_pct=round(100*exposed/hits, 4),
                         pass_pct=round(100*(hits-exposed)/hits, 4),
                         exposed_frames=[f["frame"] for f in frames if f[name]["exposed"]],
                         worst_frame=worst["frame"] if exposed else None, worst=worst[name],
                         top_bins_xy_count=[[x,y,n] for (x,y),n in bins[name].most_common(8)])
print("SUMMARY", json.dumps(summary))
result = dict(file=Path(bpy.data.filepath).name, sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
              action="Walk", views=views, step_px=STEP, rays_each=len(xs)*len(ys),
              mask="56 <= abs(world_x/K) <= 257, y=580..820, z=K*(1437-y)-drop, K=1.7/1354",
              denominator="rays hitting character after arm removal; first visible pant polygon by UV centroid",
              bin_size_px=20, pant_rect=list(RECT["pant"][:4]), pant_polygons=sum(pants),
              summary=summary, frames=frames)
(BASE / "drape.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
