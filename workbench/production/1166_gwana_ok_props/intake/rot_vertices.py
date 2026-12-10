"""GLB 정점 돌리기 (소품 손질 — 뼈 없는 Tripo 소품만).
rot.py <tools 폴더> <glb> yaw|pitch|roll <도> [...]  → 제자리에 굽는다 (POSITION · NORMAL · TANGENT).
yaw = Y축(위에서 보아 반시계 +) · pitch = X축 · roll = Z축. 여러 쌍이면 차례대로.
info 모드: rot.py <tools> <glb> info → 위 띠 · 바닥 띠의 주축 각(도)."""
import math
import struct
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import albedo_ops as ao

path = sys.argv[2]
js, binc = ao.read_glb(path)


def mat(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "yaw":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    if axis == "pitch":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


prims = [p for n in js["nodes"] if "mesh" in n for p in js["meshes"][n["mesh"]]["primitives"]]
if sys.argv[3] == "info":
    P = np.vstack([ao.accessor(js, binc, p["attributes"]["POSITION"]) for p in prims])
    mn, mx = P.min(0), P.max(0)
    h = mx[1] - mn[1]
    for lo, hi in [(0, .06), (.85, 1.0)]:
        m = (P[:, 1] >= mn[1] + lo * h) & (P[:, 1] <= mn[1] + hi * h)
        q = P[m][:, [0, 2]] - P[m][:, [0, 2]].mean(0)
        w, v = np.linalg.eigh(q.T @ q)
        d = v[:, -1]
        ang = math.degrees(math.atan2(d[1], d[0]))
        ang = (ang + 90) % 180 - 90
        print("band %.2f-%.2f n=%d 주축 각(X에서 Z쪽으로) %.2f°" % (lo, hi, m.sum(), ang))
    sys.exit(0)

R = np.eye(3)
args = sys.argv[3:]
for i in range(0, len(args), 2):
    R = mat(args[i], float(args[i + 1])) @ R
out = bytearray(binc)
done = set()
for p in prims:
    for key in ("POSITION", "NORMAL", "TANGENT"):
        if key not in p["attributes"]:
            continue
        ai = p["attributes"][key]
        if ai in done:
            continue
        done.add(ai)
        a = js["accessors"][ai]
        assert a["componentType"] == 5126 and "sparse" not in a
        bv = js["bufferViews"][a["bufferView"]]
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = 4 if a["type"] == "VEC4" else 3
        stride = bv.get("byteStride", 0) or 4 * n
        v = ao.accessor(js, bytes(out), ai).astype(np.float64)
        v[:, :3] = v[:, :3] @ R.T
        v = v.astype(np.float32)
        for k, row in enumerate(v):
            struct.pack_into("<%df" % n, out, start + k * stride, *row.tolist())
        if key == "POSITION":
            a["min"], a["max"] = v.min(0).astype(float).tolist(), v.max(0).astype(float).tolist()
ao.write_glb(path, js, bytes(out))
print("돌림 끝", path, args)
