"""#1563. Git f92503027의 추적 파일만 읽어서 만드는 독립 동작 목록.

python C:/workspace/joseon-assets/reports/1563/scripts/source_inventory.py
게임과 임포트 캐시를 열지 않는다. 보고서의 같은 이름 JSON과 CSV만 갱신한다.
"""
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import struct
import subprocess

ROOT = Path("C:/workspace/joseon")
OUT = Path("C:/workspace/joseon-assets/reports/1563/data")
REV = "f9250302767914fe35024545c4a331757b164bb3"
GIT = ["git", "-C", str(ROOT)]
ASSET = "assets/"
MODEL = "data/models/"
OTHER_3D = {".gltf", ".dae", ".fbx", ".bvh", ".blend", ".vrm", ".anim", ".scn", ".escn"}
SCRIPTS = ("actors/", "core/", "world/", "data/", "ui/", "assets/")
CODE = {
    "centipede": ["actors/enemy.gd:329", "actors/serpent_tail.gd:174"],
    "imugi": ["actors/enemy.gd:329", "actors/serpent_tail.gd:174"],
    "gwangbu_neok": ["actors/float_motion.gd:297"],
    "nachalnyeo": ["actors/float_motion.gd:297"],
    "sobok_gwisin": ["actors/float_motion.gd:297"],
    "honbul": ["actors/honbul_orb.gd:27", "actors/actor_visual.gd:386"],
    "locust": ["actors/locust_swarm.gd:181", "actors/float_motion.gd:297"],
}
HOLD = {
    "doho": dict.fromkeys(["slash_sweep", "slash_rise", "slash_cleave"], "data/models/doho.tres:8"),
    "gwisae": {"skill_lunge": "data/models/gwisae.tres:28"},
}
NOTES = {
    "doho": "기본 캐릭터. 분신도 같은 몸을 쓴다.",
    "gwisae": "신규 생성 잠금. 기존 저장·시험 경로에 몸이 있다. core/class_def.gd:9~19",
    "gumiho_h2": "별도 정의는 후보. 같은 GLB를 boss_gumiho가 사람 탈로 쓴다. data/models/boss_gumiho.tres:4",
    "boss_gumiho": "사람 탈. 싸우기 전에 gumiho_y2로 전환하므로 공격이 비어 있다. data/models/boss_gumiho.tres:4",
    "gumiho_y1": "네발 보류. data/models/boss_gumiho.tres:4",
    "gumiho_y2": "전투 중 교체 몸. actors/boss_gumiho.gd:12",
    "jumo": "대기 자세 고정. data/npcs/jumo.tres:24",
}


def tree():
    raw = subprocess.check_output(GIT + ["ls-tree", "-rz", REV])
    items = {}
    for line in raw.split(b"\0"):
        if not line:
            continue
        entry, name = line.split(b"\t", 1)
        _, kind, oid = entry.split()
        if kind == b"blob":
            items[name.decode()] = oid
    return items


def selected_blobs(files):
    # 한 번의 Git 읽기로 파일명이 같은 다른 작업 트리·미반입본·임포트 캐시 혼입을 피한다.
    with subprocess.Popen(GIT + ["cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as git:
        for name, oid in files.items():
            if not (name.endswith((".glb", ".res", ".tres", ".tscn", "_meta.json", ".gdshader"))
                    or (name.startswith(ASSET) and name.endswith(("_sheet.png", "_sheet.webp")))
                    or name == "assets/ui/front/README.md"
                    or (name.endswith(".gd") and name.startswith(SCRIPTS))):
                continue
            git.stdin.write(oid + b"\n")
            git.stdin.flush()
            got, kind, size = git.stdout.readline().split()
            data = git.stdout.read(int(size))
            if got != oid or kind != b"blob" or len(data) != int(size) or git.stdout.read(1) != b"\n":
                raise ValueError(name)
            yield name, data
        git.stdin.close()
        if git.wait():
            raise RuntimeError("Git 자료 읽기 실패")


def glb_row(name, data):
    magic, version, length, json_len, tag = struct.unpack("<4sIII4s", data[:20])
    if (magic, version, length, tag) != (b"glTF", 2, len(data), b"JSON") or json_len > length - 20:
        raise ValueError("GLB 머리 확인 필요 " + name)
    meta = json.loads(data[20:20 + json_len])
    animations = meta.get("animations", [])
    names = [a.get("name", "") for a in animations]
    if len(set(names)) != len(names) or "" in names:
        raise ValueError("이름 없는 클립 또는 중복 " + name)
    return {"path": name, "embedded": sorted(names), "skins": len(meta.get("skins", [])),
            "channels": {a["name"]: len(a["channels"]) for a in animations}}


def image_dimensions(data):
    # PNG·WebP 파일 머리의 실제 저장 해상도만 읽는다.
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return (1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little"))
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (1 + (bits & 16383), 1 + ((bits >> 14) & 16383))
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return w & 16383, h & 16383
    raise ValueError("시트 머리 확인 필요")


def scalar(text, field):
    m = re.search(r'(?m)^' + re.escape(field) + r'\s*=\s*&?"([^"]*)"', text)
    return m[1] if m else ""


def overrides(text):
    m = re.search(r"(?ms)^clip_files\s*=\s*(\{.*?^\})", text)
    result = json.loads(m[1]) if m else {}
    if len(result) != len(re.findall(r'(?m)^"[^"]+": "res://[^"]+\.res"', text)):
        raise ValueError("clip_files 구문 확인 필요")
    return result


def main():
    files = tree()
    glbs, resources, texts, dimensions = {}, {}, {}, {}
    for name, blob in selected_blobs(files):
        if name.endswith(".glb"):
            glbs[name] = glb_row(name, blob)
        elif name.endswith(("_sheet.png", "_sheet.webp")):
            dimensions[name] = image_dimensions(blob)
        elif name.endswith(".res"):
            if blob[:4] not in (b"RSRC", b"RSCC"):
                raise ValueError("Godot 리소스 머리 확인 필요 " + name)
            resources[name] = {"header": blob[:4].decode(), "sha256": hashlib.sha256(blob).hexdigest(),
                               "bytes": len(blob), "bindings": []}
        else:
            texts[name] = blob.decode("utf-8-sig")

    # 데이터를 가리키는 경로와 규칙에 따라 동적으로 조립하는 경로를 나눈다.
    uses, shared = defaultdict(list), defaultdict(list)
    missing_literal, missing_model, other_tracks = [], [], []
    for name, text in texts.items():
        if not name.endswith((".gd", ".tres", ".tscn")):
            continue
        if name.endswith((".tres", ".tscn")):
            for line, m in enumerate(text.splitlines(), 1):
                if re.search(r'^\[(?:node|gd_resource|sub_resource) [^]]*type="(?:Animation|AnimationPlayer|AnimationLibrary|AnimationTree|AnimatedSprite[23]D|SpriteFrames)"', m):
                    other_tracks.append(f"{name}:{line}")
        if not name.startswith(SCRIPTS):
            continue
        for line, s in enumerate(text.splitlines(), 1):
            s = s.split("#", 1)[0] if name.endswith(".gd") else s.split(";", 1)[0]
            for k in re.findall(r'"res://data/models/([\w-]+)\.tres"', s):
                uses[k].append(f"{name}:{line}")
            for k in re.findall(r'"res://([\w./-]+\.(?:glb|res))"', s):
                if k not in files:
                    missing_literal.append({"where": f"{name}:{line}", "path": k})
        if name.startswith("data/classes/") and name.endswith(".tres"):
            k = scalar(text, "model_id")
            if MODEL + k + ".tres" in files:
                uses[k].append(name + " → actors/player.gd:164")
    models, excluded = {}, []
    for name, text in texts.items():
        if not name.startswith(MODEL) or not name.endswith(".tres"):
            continue
        if 'script_class="ModelDef"' not in text.splitlines()[0]:
            excluded.append(name)
            continue
        key = PurePosixPath(name).stem
        scene = scalar(text, "scene_path").removeprefix("res://")
        shared[scene].append(key)
        embedded = glbs.get(scene, {}).get("embedded", [])
        replacements = overrides(text)
        aux = dict(re.findall(r'(?m)^(\w+_scene) = "(res://[^"]+)"', text))
        for field, ref in {"scene_path": scene, **aux, **replacements}.items():
            if ref.removeprefix("res://") not in files:
                missing_model.append({"model": key, "field": field, "path": ref})
        for slot, ref in replacements.items():
            raw = ref.removeprefix("res://")
            if raw in resources:
                resources[raw]["bindings"].append(f"{key}/{slot}")
        final = sorted(set(embedded) | set(replacements))
        shadowed = sorted(set(embedded) & set(replacements))
        added = sorted(set(replacements) - set(embedded))
        refs = sorted(set(uses[key]))
        roles = [role for prefix, role in (
            ("data/enemies/", "적"), ("data/npcs/", "NPC"), ("data/classes/", "주인공"),
            ("actors/ally.gd", "소환·분신"), ("actors/boss_", "보스 교체"),
            ("world/town_residents.gd", "배경 주민")) if any(s.startswith(prefix) for s in refs)]
        models[key] = {
            "id": scalar(text, "id"), "path": name, "scene": "res://" + scene,
            "roles": roles, "references": refs, "note": NOTES.get(key, "" if refs else "직접 참조 미확인"),
            "embedded": embedded, "clip_files": replacements, "shadowed": shadowed,
            "added": added, "final": final, "held_clips": HOLD.get(key, {}),
            "code_only": CODE.get(key, []), "auxiliary_scenes": aux,
            "declared_motion": dict(re.findall(r'(?m)^((?:anim_\w+|attack_prefix|cast_clip|flurry_finisher)) = "([^"]*)"', text)),
        }
        if not set(HOLD.get(key, {})).issubset(final):
            raise ValueError("보관 클립 이름 확인 필요 " + key)

    assets = [g for g in glbs if g.startswith(ASSET)]
    animated = [g for g in assets if glbs[g]["embedded"]]
    sheets = []
    for path in files:
        if not path.startswith("assets/") or not path.endswith(("_sheet.webp", "_sheet.png")):
            continue
        group = ("대화 초상" if path.startswith("assets/portraits/") else
                 "선택 화면" if path.startswith("assets/ui/front/figures/") else
                 "효과" if path.startswith("assets/vfx/") else "그 밖의 시트")
        meta = path.rsplit("_sheet.", 1)[0] + "_meta.json"
        info = json.loads(texts.get(meta, "{}"))
        source = meta
        if path == "assets/ui/front/door_tail_shadow_sheet.png" and meta not in files:
            source = "assets/ui/front/README.md"
            if "256×512 × 8칸" not in texts[source]:
                raise ValueError("꼬리 그림자 칸 정보 확인 필요")
            info = dict(cols=8, rows=1, total=8, fw=256, fh=512)
            source += ":9"
        w, h = dimensions[path]
        cols, rows, n, fw, fh = [int(info[k]) for k in ("cols", "rows", "total", "fw", "fh")]
        sheets.append({"path": path, "type": group, "frame_source": source, "frames": n,
                       "fps": info.get("fps"), "pixels": [w, h], "cell": [fw, fh], "grid": [cols, rows],
                       "bounds_ok": (0 < n <= cols * rows and 0 < fw * cols <= w and 0 < fh * rows <= h)})
    bad_sheets = [r["path"] for r in sheets if not r["bounds_ok"]]
    live_shaders = [p for p, s in texts.items() if p.endswith(".gdshader") and
                    re.search(r"\bTIME\b", re.sub(r"//[^\n]*|/\*.*?\*/", "", s, flags=re.S))]
    unbound = [g for g in animated if g not in shared]
    unused = [r for r, rec in resources.items() if r.startswith(ASSET) and not rec["bindings"]]
    unlinked = sorted(k for k, rec in models.items() if not rec["references"])
    count = lambda field: sum(len(m[field]) for m in models.values())
    summary = {
        "model_defs": len(models), "model_defs_with_clips": sum(bool(m["final"]) for m in models.values()),
        "code_only": sum(bool(m["code_only"]) for m in models.values()),
        "scenes": len(shared), "shared_scenes": sum(len(v) > 1 for v in shared.values()),
        "asset_glbs": len(assets), "asset_animated_glbs": len(animated),
        "asset_embedded_clips": sum(len(glbs[g]["embedded"]) for g in animated),
        "asset_res": sum(r.startswith(ASSET) for r in resources),
        "repo_glbs": len(glbs), "repo_animated_glbs": sum(bool(r["embedded"]) for r in glbs.values()),
        "repo_embedded_clips": sum(len(r["embedded"]) for r in glbs.values()),
        "repo_res": len(resources), "models_with_clip_files": sum(bool(m["clip_files"]) for m in models.values()),
        "embedded_slots": count("embedded"), "clip_file_slots": count("clip_files"),
        "distinct_clip_files": len({r for m in models.values() for r in m["clip_files"].values()}),
        "shadowed_slots": count("shadowed"), "added_slots": count("added"), "final_slots": count("final"),
        "held_clips": count("held_clips"), "unlinked_models": len(unlinked),
        "unlinked_slots": sum(len(models[k]["final"]) for k in unlinked),
        "auxiliary_bindings": count("auxiliary_scenes"), "missing_model_refs": len(missing_model),
        "missing_literal_refs": len(missing_literal), "unbound_animated_asset_glbs": len(unbound),
        "unbound_asset_res": len(unused), "sheet_groups": dict(Counter(r["type"] for r in sheets)),
        "sheet_frames": sum(r["frames"] for r in sheets), "sheet_bounds_errors": len(bad_sheets),
        "game_sheet_count": len(sheets), "shaders_with_time": len(live_shaders),
    }
    if (summary["final_slots"] != summary["embedded_slots"] + summary["added_slots"]
            or summary["clip_file_slots"] != summary["shadowed_slots"] + summary["added_slots"]
            or set(CODE) != {k for k, rec in models.items() if not rec["final"]}):
        raise ValueError("클립 수 또는 코드형 목록 대조 필요")
    report = {
        "revision": REV,
        "summary": summary,
        "method": [
            "git ls-tree 및 cat-file로 지정 커밋의 추적 파일만 읽었다. 로컬 캐시와 외부 원본은 분모 밖이다.",
            "파일명 기준 ModelDef 한 개의 GLB 내장 이름과 clip_files 키 합집합이 final이다. 같은 이름은 .res가 우선한다.",
            "동일 GLB라도 모델마다 크기·잘라 쓰는 구간·재생 배율·무기·공격 갈래가 달라 각각 센다. 날짜가 다른 원본과 교체본은 중복 집계하지 않는다.",
            "실제로 플레이한 횟수나 접근 가능한 동작 수가 아니다. 명시적 보관 4건과 직접 참조 미확인 몸도 final에 포함했다. 모든 이름을 게임 실행 결과와 따로 대조해야 한다.",
            "목록의 .res는 이름과 바인딩 경로, 파일 헤더와 해시까지 확인했다. 스켈레톤 호환성·재생 가능성은 런타임 검사 대상이다.",
            "직접 참조는 게임 코드와 데이터의 경로 문자열, 클래스 model_id를 대조했다. 동적 문자열이나 임의의 도구 실행까지 추론하지 않는다.",
            "자료의 경로는 저장소 기준이다. scene·clip_files·auxiliary_scenes는 Godot의 res:// 경로를 유지한다.",
        ],
        "models": models,
        "excluded_non_models": excluded,
        "shared_scenes": {k: v for k, v in shared.items() if len(v) > 1},
        "unlinked_model_defs": unlinked,
        "missing_model_refs": missing_model,
        "missing_game_literal_refs": missing_literal,
        "animated_asset_glbs_without_modeldef": unbound,
        "asset_res_without_modeldef": unused,
        "glb_inventory": [dict(g, models=shared.get(k, [])) for k, g in glbs.items()],
        "res_inventory": resources,
        "other_sources": {
            "non_game_glbs": [k for k in glbs if not k.startswith(ASSET)],
            "non_game_res": [k for k in resources if not k.startswith(ASSET)],
            "other_3d_or_binary_scenes": [k for k in files if PurePosixPath(k).suffix.lower() in OTHER_3D],
            "scene_animation_declarations": other_tracks,
            "sheets": sheets,
            "sheet_bounds_errors": bad_sheets,
            "shaders_with_time": live_shaders,
            "recordings": [k for k in files if PurePosixPath(k).suffix.lower() in
                           {".gif", ".mp4", ".webm", ".ogv", ".mov", ".mkv", ".avi"}],
            "notes": [
                "시험용 probe_rig.glb와 손맛 실험장 S1282T의 귀새 skill_throw 시안은 게임 모델 분모에서 제외했다. data/models/gwisae.tres:27",
                "코드형 7종은 클립 수와 별도로 집계한다. 지네와 이무기의 마디, 넋과 귀신의 부유, 혼불 발광·황충 군집의 경로는 각 모델 code_only에 있다.",
                "무기·칼집·시전 손은 actors/actor_attachments.gd:18 및 actors/actor_visual.gd:619에서 부착·표시한다. 소켓 위치, 스프링과 자락은 별도 확인 대상이다.",
                "게임에서만 보이는 조합에는 귀새 탈 상체 겹(actors/gwisae_arts.gd:178), 보스 공격 시계(actors/boss_gumiho.gd:320), 꼬리(actors/gumiho_tails.gd:85), 주민 일 동작 선택(world/town_residents.gd:230)이 있다.",
                "도호의 run_stop 14종, 시전 갈래, 연타 끝 kick_spin은 ModelDef에서 이름을 조합한다. data/models/doho.tres:38,149,198",
                "청연은 캐릭터 선택 화면의 준비 중 슬롯이다. core/class_def.gd:9~19에 구현된 클래스와 구분돼 있고 전용 3D ModelDef가 없다.",
                "시트는 assets의 *_sheet.webp·*_sheet.png 해상도를 *_meta.json의 격자와 대조했다. 문간 꼬리 그림자는 별도 메타가 없어 README의 8칸 규격으로 확인했다. 픽셀 내용·발동 여부는 판정하지 않는다. ui/dialogue_portrait.gd:466, ui/front_stage.gd:252, core/vfx.gd:1919.",
                "트윈·입자·화면 전환은 3D 클립 수와 별개다. shaders_with_time은 주석 밖 TIME을 쓰는 .gdshader 후보이며 스크립트로 타이밍을 보내는 셰이더는 빠질 수 있다.",
                "scene_animation_declarations는 .tscn·.tres 안의 명시적 애니메이션 관련 선언 위치다. 플러그인 예시도 포함하므로 선언 개수를 동작 수로 해석하지 않는다. recordings는 문서·시험에 포함된 동영상 및 GIF 경로다.",
            ],
        },
    }
    OUT.mkdir(parents=True, exist_ok=True)
    jpath, cpath = OUT / "source_inventory.json", OUT / "source_inventory.csv"
    jpath.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with cpath.open("w", encoding="utf-8-sig", newline="") as f:
        csvout = csv.writer(f)
        csvout.writerow(["모델 파일명", "역할", "동작", "적용 자료", "적용 경로", "가려진 내장본", "비고"])
        for key, m in models.items():
            for clip in m["final"] or [""]:
                src = m["clip_files"].get(clip, m["scene"])
                kind = ("코드형" if not clip else "동명 교체" if clip in m["shadowed"] else
                        "별도 추가" if clip in m["added"] else "내장")
                note = "보관 " + m["held_clips"][clip] if clip in m["held_clips"] else m["note"]
                csvout.writerow([key, " · ".join(m["roles"]), clip, kind, src,
                                 m["scene"] if clip in m["shadowed"] else "", note])
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("직접 참조 미확인", unlinked)
    print("모델 참조 누락", missing_model)
    print("경로 확인 대상", missing_literal[:12])
    print("별도 자료", report["other_sources"]["non_game_glbs"], report["other_sources"]["non_game_res"])
    print("애니메이션 선언", other_tracks[:12])
    print("산출물", jpath, cpath)
    print("시트 격자 확인 대상", bad_sheets)
    if missing_model or unbound or unused or bad_sheets:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
