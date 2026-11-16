# -*- coding: utf-8 -*-
"""환경 GLB 전수 — 삼각형·정점·재질·텍스처·연결 덩이·텍셀 밀도. 읽기 전용."""
import sys, os, json, struct, io, glob
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF"
    off = 12
    js = None
    binb = b""
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binb = chunk
        off += 8 + clen
    return js, binb


def accessor(js, binb, idx):
    a = js["accessors"][idx]
    bv = js["bufferViews"][a["bufferView"]]
    dt = CT[a["componentType"]]
    n = NC[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0)
    item = np.dtype(dt).itemsize * n
    cnt = a["count"]
    if stride and stride != item:
        raw = np.frombuffer(binb, dtype=np.uint8, count=stride * (cnt - 1) + item, offset=start)
        idxs = (np.arange(cnt)[:, None] * stride + np.arange(item)[None, :]).ravel()
        arr = np.frombuffer(raw[idxs].tobytes(), dtype=dt).reshape(cnt, n)
    else:
        arr = np.frombuffer(binb, dtype=dt, count=cnt * n, offset=start).reshape(cnt, n)
    arr = arr.astype(np.float64) if dt != np.uint32 and dt != np.uint16 and dt != np.uint8 or a.get("normalized") else arr
    if a.get("normalized"):
        mx = {np.int8: 127.0, np.uint8: 255.0, np.int16: 32767.0, np.uint16: 65535.0}[dt]
        arr = arr.astype(np.float64) / mx
    return arr


def node_matrix(n):
    if "matrix" in n:
        return np.array(n["matrix"], dtype=np.float64).reshape(4, 4).T
    m = np.eye(4)
    t = n.get("translation", [0, 0, 0])
    r = n.get("rotation", [0, 0, 0, 1])
    s = n.get("scale", [1, 1, 1])
    x, y, z, w = r
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m[:3, :3] = R @ np.diag(s)
    m[:3, 3] = t
    return m


def analyze(path):
    js, binb = load_glb(path)
    out = {"file": os.path.basename(path), "path": path.replace("\\", "/"), "bytes": os.path.getsize(path)}
    ext = js.get("extensionsUsed", [])
    out["ext"] = ext
    if any(e in ext for e in ("KHR_draco_mesh_compression", "EXT_meshopt_compression")):
        out["error"] = "compressed"
        return out
    # 마디 변환
    nodes = js.get("nodes", [])
    world = {}

    def walk(i, parent):
        m = parent @ node_matrix(nodes[i])
        world[i] = m
        for c in nodes[i].get("children", []):
            walk(c, m)

    scene = js["scenes"][js.get("scene", 0)]
    for r in scene["nodes"]:
        walk(r, np.eye(4))
    P = []   # 위치
    T = []   # 삼각형 색인(전체)
    UVs = []
    tri_mat = []
    base = 0
    mats_used = set()
    for ni, n in enumerate(nodes):
        if "mesh" not in n or ni not in world:
            continue
        m = world[ni]
        for prim in js["meshes"][n["mesh"]]["primitives"]:
            if prim.get("mode", 4) != 4:
                continue
            pos = accessor(js, binb, prim["attributes"]["POSITION"]).astype(np.float64)
            pos = pos @ m[:3, :3].T + m[:3, 3]
            if "indices" in prim:
                idx = accessor(js, binb, prim["indices"]).astype(np.int64).ravel()
            else:
                idx = np.arange(len(pos), dtype=np.int64)
            tri = idx.reshape(-1, 3)
            if "TEXCOORD_0" in prim["attributes"]:
                uv = accessor(js, binb, prim["attributes"]["TEXCOORD_0"]).astype(np.float64)
            else:
                uv = np.zeros((len(pos), 2))
            P.append(pos)
            UVs.append(uv)
            T.append(tri + base)
            mi = prim.get("material", -1)
            mats_used.add(mi)
            tri_mat.append(np.full(len(tri), mi))
            base += len(pos)
    if not P:
        out["error"] = "no mesh"
        return out
    P = np.vstack(P)
    UV = np.vstack(UVs)
    T = np.vstack(T)
    tri_mat = np.concatenate(tri_mat)
    mn, mx = P.min(0), P.max(0)
    size = mx - mn
    out["size"] = [round(float(v), 4) for v in size]
    out["tris"] = int(len(T))
    out["verts"] = int(len(P))
    out["mats"] = len(mats_used)
    # 재질
    mlist = js.get("materials", [])
    ds = []
    am = []
    texdims = []
    has_normal = False
    has_orm = False
    albedo_img = None
    for mi in sorted(mats_used):
        if mi < 0:
            continue
        mat = mlist[mi]
        ds.append(bool(mat.get("doubleSided", False)))
        am.append(mat.get("alphaMode", "OPAQUE"))
        pbr = mat.get("pbrMetallicRoughness", {})
        if "normalTexture" in mat:
            has_normal = True
        if "metallicRoughnessTexture" in pbr:
            has_orm = True
        bt = pbr.get("baseColorTexture")
        if bt is not None:
            tex = js["textures"][bt["index"]]
            src = tex.get("source")
            if src is None:
                src = tex.get("extensions", {}).get("EXT_texture_webp", {}).get("source")
            img = js["images"][src]
            try:
                if "bufferView" in img:
                    bv = js["bufferViews"][img["bufferView"]]
                    raw = binb[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
                    im = Image.open(io.BytesIO(raw))
                else:
                    im = Image.open(os.path.join(os.path.dirname(path), img["uri"]))
                texdims.append(list(im.size))
                if albedo_img is None:
                    albedo_img = im
            except Exception as e:
                texdims.append([0, 0])
    out["double_sided"] = ds
    out["alpha"] = am
    out["tex"] = texdims
    out["normal_map"] = has_normal
    out["orm_map"] = has_orm
    # 연결 덩이 — 위치 맞붙이기(상자 대각선의 1e-5)
    diag = float(np.linalg.norm(size)) or 1.0
    q = np.round((P - mn) / (diag * 1e-5)).astype(np.int64)
    _, inv = np.unique(q, axis=0, return_inverse=True)
    inv = inv.ravel()
    W = inv[T]
    nv = int(inv.max()) + 1
    out["welded_verts"] = nv
    # 넓이
    a = P[T[:, 0]]; b = P[T[:, 1]]; c = P[T[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    good = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])
    rows = np.concatenate([W[:, 0], W[:, 1]])
    cols = np.concatenate([W[:, 1], W[:, 2]])
    g = coo_matrix((np.ones(len(rows), dtype=np.int8), (rows, cols)), shape=(nv, nv))
    ncomp, labels = connected_components(g, directed=False)
    tl = labels[W[:, 0]]
    used = np.unique(tl)
    comp_tris = np.bincount(tl, minlength=ncomp)
    comp_area = np.bincount(tl, weights=area, minlength=ncomp)
    comp_tris_u = comp_tris[used]
    comp_area_u = comp_area[used]
    out["comps"] = int(len(used))
    out["tris_per_comp"] = round(float(len(T)) / max(1, len(used)), 2)
    small = comp_tris_u <= 4
    out["small_comps"] = int(small.sum())
    out["small_tri_frac"] = round(float(comp_tris_u[small].sum()) / max(1, len(T)), 4)
    tot_area = float(area.sum()) or 1e-12
    out["small_area_frac"] = round(float(comp_area_u[small].sum()) / tot_area, 4)
    # 덩이 크기 구간(삼각형 수): 1-2, 3-4, 5-20, 21-200, 200+
    bins = [0, 2, 4, 20, 200, 10 ** 9]
    hist = []
    for i in range(5):
        sel = (comp_tris_u > bins[i]) & (comp_tris_u <= bins[i + 1])
        hist.append([int(sel.sum()), round(float(comp_area_u[sel].sum()) / tot_area, 3)])
    out["comp_hist"] = hist
    out["largest_comp_tri_frac"] = round(float(comp_tris_u.max()) / max(1, len(T)), 3)
    # 열린 테두리(변을 한 삼각형만 가진 변의 비) — 낱 판·찢긴 면 지표
    e = np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]])
    e.sort(axis=1)
    ek = e[:, 0] * nv + e[:, 1]
    _, cnt = np.unique(ek, return_counts=True)
    out["open_edge_frac"] = round(float((cnt == 1).sum()) / max(1, len(cnt)), 4)
    out["nonmanifold_edge_frac"] = round(float((cnt > 2).sum()) / max(1, len(cnt)), 4)
    # 변 맞닿음 덩이 — 삼각형이 마디, 변(맞붙인 정점 둘)을 같이 쓰면 이웃
    nt = len(T)
    tid = np.concatenate([np.arange(nt), np.arange(nt), np.arange(nt)])
    order = np.argsort(ek, kind="stable")
    eks = ek[order]; tids = tid[order]
    same = eks[1:] == eks[:-1]
    r2 = tids[:-1][same]; c2 = tids[1:][same]
    g2 = coo_matrix((np.ones(len(r2), dtype=np.int8), (r2, c2)), shape=(nt, nt))
    nc2, lab2 = connected_components(g2, directed=False)
    ct2 = np.bincount(lab2, minlength=nc2)
    ca2 = np.bincount(lab2, weights=area, minlength=nc2)
    out["ecomps"] = int(nc2)
    out["tris_per_ecomp"] = round(float(nt) / max(1, nc2), 2)
    sm2 = ct2 <= 4
    out["esmall_comps"] = int(sm2.sum())
    out["esmall_tri_frac"] = round(float(ct2[sm2].sum()) / max(1, nt), 4)
    out["esmall_area_frac"] = round(float(ca2[sm2].sum()) / tot_area, 4)
    mid2 = (ct2 > 4) & (ct2 <= 40)
    out["emid_comps"] = int(mid2.sum())
    out["emid_area_frac"] = round(float(ca2[mid2].sum()) / tot_area, 4)
    out["elargest_tri_frac"] = round(float(ct2.max()) / max(1, nt), 3)
    # 삼각형 크기(제 크기 유닛)
    out["tri_edge_median"] = round(float(np.median(np.sqrt(2.0 * area[area > 0]))) if (area > 0).any() else 0.0, 5)
    out["area"] = round(tot_area, 4)
    # UV 넓이·텍셀 밀도(제 크기 유닛당 텍셀)
    ua = UV[T[:, 0]]; ub = UV[T[:, 1]]; uc = UV[T[:, 2]]
    uv_area = 0.5 * np.abs((ub[:, 0] - ua[:, 0]) * (uc[:, 1] - ua[:, 1]) - (uc[:, 0] - ua[:, 0]) * (ub[:, 1] - ua[:, 1]))
    out["uv_fill"] = round(float(uv_area.sum()), 3)
    if texdims and texdims[0][0] > 0:
        w, h = texdims[0]
        ok = (area > 1e-12) & (uv_area > 1e-14)
        dens = np.sqrt(uv_area[ok] * w * h / area[ok])
        if len(dens):
            order = np.argsort(dens)
            cw = np.cumsum(area[ok][order])
            med = float(dens[order][np.searchsorted(cw, cw[-1] * 0.5)])
            out["texel_per_unit_native"] = round(med, 1)
            out["texel_per_unit_native_mean"] = round(float(np.sqrt(uv_area[ok].sum() * w * h / area[ok].sum())), 1)
        # 알베도 잔 결 — 밝기 평균·표준편차, 이웃 화소 차(원본 해상도)
        try:
            im = albedo_img.convert("RGB")
            arr = np.asarray(im, dtype=np.float32)
            L = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
            out["albedo_L_mean"] = round(float(L.mean()), 1)
            out["albedo_L_std"] = round(float(L.std()), 1)
            mxc = arr.max(2); mnc = arr.min(2)
            sat = np.where(mxc > 0, (mxc - mnc) / np.maximum(mxc, 1), 0)
            out["albedo_sat_mean"] = round(float(sat.mean()), 3)
            out["_albedo_small"] = None
        except Exception:
            pass
    return out


if __name__ == "__main__":
    root = sys.argv[1]
    outp = sys.argv[2]
    files = []
    for sub in ("props", "buildings", "tilekit_cave", "tilekit_stone"):
        files += glob.glob(os.path.join(root, "assets", "models", sub, "**", "*.glb"), recursive=True)
    res = []
    for f in sorted(files):
        try:
            r = analyze(f)
        except Exception as ex:
            r = {"file": os.path.basename(f), "path": f.replace("\\", "/"), "error": repr(ex)}
        r.pop("_albedo_small", None)
        res.append(r)
        print(r.get("file"), r.get("tris"), r.get("comps"), r.get("small_tri_frac"), r.get("tex"), r.get("error", ""), flush=True)
    with open(outp, "w", encoding="utf-8") as fo:
        json.dump(res, fo, ensure_ascii=False, indent=1)
