# -*- coding: utf-8 -*-
"""맞붙이는 허용 오차를 키워 가며 열린 변 비·변 덩이 수를 다시 잰다 — 실금(미세 틈)인지 진짜 낱 조각인지 가른다."""
import sys, json, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import glb_audit as G

def probe(path):
    js, binb = G.load_glb(path)
    nodes = js.get("nodes", []); world = {}
    def walk(i, parent):
        m = parent @ G.node_matrix(nodes[i]); world[i] = m
        for c in nodes[i].get("children", []): walk(c, m)
    for r in js["scenes"][js.get("scene", 0)]["nodes"]: walk(r, np.eye(4))
    P = []; T = []; base = 0
    for ni, n in enumerate(nodes):
        if "mesh" not in n or ni not in world: continue
        m = world[ni]
        for prim in js["meshes"][n["mesh"]]["primitives"]:
            pos = G.accessor(js, binb, prim["attributes"]["POSITION"]).astype(np.float64)
            pos = pos @ m[:3, :3].T + m[:3, 3]
            idx = G.accessor(js, binb, prim["indices"]).astype(np.int64).ravel() if "indices" in prim else np.arange(len(pos))
            P.append(pos); T.append(idx.reshape(-1, 3) + base); base += len(pos)
    P = np.vstack(P); T = np.vstack(T)
    size = P.max(0) - P.min(0); diag = float(np.linalg.norm(size))
    res = {}
    tree = cKDTree(P)
    for tol in (1e-5, 1e-3, 3e-3, 1e-2):
        pairs = tree.query_pairs(diag * tol, output_type="ndarray")
        n = len(P)
        g = coo_matrix((np.ones(len(pairs), dtype=np.int8), (pairs[:, 0], pairs[:, 1])), shape=(n, n)) if len(pairs) else coo_matrix((n, n), dtype=np.int8)
        nv, inv = connected_components(g, directed=False)
        W = inv[T]
        good = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2])
        W = W[good]
        e = np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]); e.sort(axis=1)
        ek = e[:, 0] * nv + e[:, 1]
        u, cnt = np.unique(ek, return_counts=True)
        nt = len(W)
        tid = np.concatenate([np.arange(nt)] * 3)
        order = np.argsort(ek, kind="stable"); eks = ek[order]; tids = tid[order]
        same = eks[1:] == eks[:-1]
        g2 = coo_matrix((np.ones(int(same.sum()), dtype=np.int8), (tids[:-1][same], tids[1:][same])), shape=(nt, nt))
        nc2, _ = connected_components(g2, directed=False)
        res[tol] = (round(float((cnt == 1).sum()) / max(1, len(cnt)), 3), int(nc2), nt)
    return diag, res

if __name__ == "__main__":
    import os
    root = "C:/workspace/joseon/assets/models/props/"
    for f in sys.argv[1:]:
        diag, res = probe(root + f + ".glb")
        print(f, "diag=%.2f" % diag, " | ".join("tol %g: open %.3f ecomps %d tris %d" % (t, *v) for t, v in res.items()))
