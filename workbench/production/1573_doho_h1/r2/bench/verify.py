"""#1573 비압축 GLB 두 파일 검사. python verify.py [hero.glb doho_h1.glb] [-o 결과.json]"""
import argparse
import hashlib
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
TYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def unpack(path, report):
    raw = path.read_bytes()
    report.update(file_bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    magic, ver, size, n, kind = struct.unpack_from("<4sIII4s", raw)
    need((magic, ver, size, kind) == (b"glTF", 2, len(raw), b"JSON"), "GLB 머리 또는 크기")
    size, kind = struct.unpack_from("<I4s", raw, 20 + n)
    data = memoryview(raw)[28+n:]
    need(kind == b"BIN\0" and size == len(data), "BIN 길이")
    doc = json.loads(raw[20:20+n])
    buf, = doc["buffers"]
    need("uri" not in buf and 0 <= size - buf["byteLength"] < 4, "내장 버퍼")
    views, arrays = [], []
    for v in doc["bufferViews"]:
        i, length = v.get("byteOffset", 0), v["byteLength"]
        need(v["buffer"] == 0 and 0 <= i < i + length <= buf["byteLength"], "버퍼 범위")
        views.append(data[i:i+length])
    nonfinite = {}
    for i, a in enumerate(doc["accessors"]):
        vi = a["bufferView"]
        need("sparse" not in a and a["count"] > 0, "비압축 연속·교차 배열만 지원")
        dtype = np.dtype(TYPES[a["componentType"]])
        width = WIDTHS[a["type"]]
        stride = doc["bufferViews"][vi].get("byteStride", width * dtype.itemsize)
        need(stride >= width * dtype.itemsize, "배열 간격 오류")
        x = np.ndarray((a["count"], width), dtype, views[vi], a.get("byteOffset", 0),
                       strides=(stride, dtype.itemsize))
        if a.get("normalized"):
            x = np.maximum(x.astype(float) / np.iinfo(dtype).max, -1)
        if not np.isfinite(x).all():
            nonfinite[i] = int((~np.isfinite(x)).sum())
        arrays.append(x)
    report.update(nonfinite=sum(nonfinite.values()), nonfinite_accessors=nonfinite)
    need(not nonfinite, "NaN 또는 무한값이 든 배열")
    return doc, arrays, views


def transform(node):
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    need(abs(x*x+y*y+z*z+w*w-1) < 1e-4, "노드 회전의 길이")
    m = np.eye(4)
    m[:3, :3] = np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ]) * node.get("scale", [1, 1, 1])
    m[:3, 3] = node.get("translation", [0, 0, 0])
    return m


def inspect(path, game, report):
    doc, arrays, views = unpack(path, report)
    nodes, meshes = doc["nodes"], doc["meshes"]
    mats, images = doc["materials"], doc["images"]
    skins, clips = doc.get("skins", []), doc.get("animations", [])
    errors, warnings = report["errors"], report["warnings"]
    report.update(meshes=len(meshes), materials=len(mats), skins=len(skins), images=[], clips=[])
    if (len(skins), len(clips), len(mats), len(images)) != ((1, 2, 1, 2) if game else (0, 0, 3, 1)):
        errors.append("스킨·동작·재질·이미지 개수 불일치")
    albedo=doc["textures"][mats[0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
    if game:
        surface=mats[0]["pbrMetallicRoughness"]["metallicRoughnessTexture"]
        need(doc["textures"][surface["index"]]["source"]!=albedo, "거칠기/금속도 별도 지도")
    for image_id,image in enumerate(images):
        blob = views[image["bufferView"]]
        with Image.open(io.BytesIO(blob)) as tex:
            tex.load()
            report["images"].append(dict(size=tex.size, format=tex.format, bytes=len(blob)))
            if tex.size != (((1024, 1024) if image_id==albedo else (512,512)) if game else (2048, 2048)):
                errors.append("텍스처 크기")
    for m in mats:
        ref = m["pbrMetallicRoughness"]["baseColorTexture"]
        need(doc["textures"][ref["index"]]["source"] == albedo and ref.get("texCoord", 0) == 0, "공통 알베도·UV 연결")

    world = {}

    def visit(i, parent):
        need(0 <= i < len(nodes) and i not in world, "노드 중복 또는 순환")
        world[i] = parent @ transform(nodes[i])
        need(np.isfinite(world[i]).all(), "노드 변환 비유한 값")
        for child in nodes[i].get("children", []):
            visit(child, world[i])

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, np.eye(4))
    actors = [i for i in world if "mesh" in nodes[i]]
    need(actors and (not game or len(actors) == len(meshes) == 1), "기본 장면의 메시 개수")
    need({nodes[i]["mesh"] for i in actors} == set(range(len(meshes))), "기본 장면에 연결되지 않은 메시")
    if game:
        skin, = skins
        joints = skin["joints"]
        need(joints and len(set(joints)) == len(joints) and set(joints) <= world.keys(), "관절 중복 또는 연결 오류")
        inverse = arrays[skin["inverseBindMatrices"]].astype(float).reshape(-1, 4, 4).transpose(0, 2, 1)
        need(len(inverse) == len(joints) and np.all(abs(np.linalg.det(inverse)) > 1e-12), "역바인드 행렬")
        palette = np.array([world[i] for i in joints]) @ inverse
        report.update(bones=len(joints), inverse_binds=len(inverse))
        for clip in clips:
            targets, duration, moving = set(), 0.0, set()
            for ch in clip["channels"]:
                node, kind = ch["target"]["node"], ch["target"]["path"]
                need(node in world and (node, kind) not in targets, "동작 대상 또는 중복 채널")
                targets.add((node, kind))
                s = clip["samplers"][ch["sampler"]]
                mode = s.get("interpolation", "LINEAR")
                need(mode in ("LINEAR", "STEP", "CUBICSPLINE"), "동작 보간")
                t, values = arrays[s["input"]], arrays[s["output"]]
                need(t.shape[1] == 1 and t[0, 0] >= 0 and np.all(np.diff(t[:, 0]) > 0), "동작 키 시간")
                width = {"rotation": 4, "translation": 3, "scale": 3}[kind]
                need(values.shape == (len(t) * (3 if mode == "CUBICSPLINE" else 1), width), "동작 키 길이")
                if mode == "CUBICSPLINE":
                    values = values[1::3]
                if kind == "rotation":
                    need(np.allclose(np.linalg.norm(values, axis=1), 1, atol=1e-4), "동작 회전의 길이")
                if node in joints and np.ptp(values, axis=0).max() > 1e-6:
                    moving.add(node)
                duration = max(duration, float(t[-1, 0]))
            report["clips"].append(dict(name=clip.get("name"), duration_s=duration,
                                        channels=len(targets), moving_bones=len(moving)))
            need(duration > 0 and moving, "움직이는 관절이 없는 클립")

    xyz, uvs, used, materials = [], [], set(), set()
    triangles = primitives = bad_area = bad_uv = 0
    max_error, influences = 0.0, 0
    for node in actors:
        actor = nodes[node]
        need(actor.get("skin") == (0 if game else None), "메시와 스킨 연결")
        for prim in meshes[actor["mesh"]]["primitives"]:
            need(prim.get("mode", 4) == 4, "삼각형 목록만 지원")
            attr = {k: arrays[v] for k, v in prim["attributes"].items()}
            pos, uv = attr["POSITION"].astype(float), attr["TEXCOORD_0"].astype(float)
            count = len(pos)
            need(all(len(a) == count for a in attr.values()), "정점 속성 길이")
            need(pos.shape == (count, 3) and uv.shape == (count, 2), "좌표·UV 규격")
            if "NORMAL" in attr and not np.allclose(np.linalg.norm(attr["NORMAL"], axis=1), 1, atol=1e-4):
                warnings.append("단위 법선이 아닌 정점 존재")
            idx = arrays[prim["indices"]] if "indices" in prim else np.arange(count)
            need(idx.dtype.kind in "iu" and idx.min() >= 0 and idx.max() < count, "인덱스 범위")
            faces = idx.reshape(-1, 3)
            if game:
                bones, weights = attr["JOINTS_0"], attr["WEIGHTS_0"].astype(float)
                need(bones.shape == weights.shape == (count, 4) and "JOINTS_1" not in attr, "정점당 4개 관절")
                need(bones.dtype.kind == "u" and bones.max() < len(joints) and weights.min() >= 0, "관절·가중치 범위")
                used.update(map(int, np.unique(bones[weights > 0])))
                influences = max(influences, int((weights > 0).sum(1).max()))
                max_error = max(max_error, float(abs(weights.sum(1)-1).max()))
                matrix = np.einsum("ni,nijk->njk", weights, palette[bones])
                pos = np.einsum("nij,nj->ni", matrix[:, :3, :3], pos) + matrix[:, :3, 3]
            else:
                pos = pos @ world[node][:3, :3].T + world[node][:3, 3]
            a, b, c = pos[faces.T]
            bad_area += int((np.linalg.norm(np.cross(b-a, c-a), axis=1) <= 1e-12).sum())
            tex = uv[faces]
            bad_uv += int((abs(np.linalg.det(tex[:, 1:] - tex[:, :1])) <= 1e-12).sum())
            triangles += len(faces)
            primitives += 1
            xyz.append(pos)
            uvs.append(uv)
            materials.add(prim["material"])
    pos, uv = np.vstack(xyz), np.vstack(uvs)
    report.update(vertices=len(pos), triangles=triangles, primitives=primitives,
                  min_xyz=pos.min(0).tolist(), max_xyz=pos.max(0).tolist(), size_m=np.ptp(pos, 0).tolist(),
                  zero_faces=bad_area, zero_uv_faces=bad_uv, uv_min=uv.min(0).tolist(), uv_max=uv.max(0).tolist())
    if bad_area or bad_uv:
        errors.append("영면적 삼각형 또는 UV 존재")
    report["uv_outside"] = int(np.any((uv < -1e-6) | (uv > 1.000001), axis=1).sum())
    if report["uv_outside"]:
        errors.append("UV 범위 초과")
    if materials != set(range(len(mats))):
        errors.append("사용 재질 불일치")
    if game:
        report.update(weighted_bones=len(used), max_influences=influences, max_weight_sum_error=max_error)
        if triangles > 15000 or max_error > 1e-5:
            errors.append("15,000삼각형 초과 또는 가중치 합 오류")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hero", nargs="?", type=Path, default=BASE.parent/"export/hero.glb")
    parser.add_argument("game", nargs="?", type=Path, default=BASE.parent/"export/doho_h1.glb")
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    result = {}
    for key, path in (("hero", args.hero), ("game", args.game)):
        report = {"file": path.name, "errors": [], "warnings": []}
        try:
            inspect(path, key == "game", report)
        except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error) as e:
            report["errors"].append(f"{type(e).__name__}: {e}")
        result[key] = report
    result["ok"] = not any(result[k]["errors"] for k in ("hero", "game"))
    text = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
    if args.output:
        need(args.output.suffix.lower() == ".json", "출력은 JSON 파일이어야 합니다")
        args.output.write_text(text+"\n", encoding="utf-8")
    print(text)
    return int(not result["ok"])


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
