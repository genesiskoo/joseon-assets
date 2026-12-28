"""#1563. 현행 스킬 트리·호출부와 별도 모델 점검의 clips를 대조한다. Godot 실행 없음."""
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

ROOT = Path("C:/workspace/joseon")
OUT = Path("C:/workspace/joseon-assets/reports/1563/data")
PC, AV, MD = "actors/player_combat.gd", "actors/actor_visual.gd", "actors/model_def.gd"
GA, BA, SC = "actors/gwisae_arts.gd", "actors/player/blade_arts.gd", "actors/player/spell_casts.gd"
EX, SH, WORLD = "actors/player/exorcism.gd", "actors/shadow_arts.gd", "world/main.gd"
SD = "skills/skill_def.gd"
inputs = {}


@lru_cache(None)
def source(name):
    f = ROOT / name if not name.startswith("@") else OUT / name[1:]
    b = f.read_bytes()
    inputs[name] = hashlib.sha256(b).hexdigest()
    return b.decode("utf-8-sig")


def field(path, name, default=""):
    m = re.search(r"(?m)^" + name + r" = (.+)$", source(path))
    return m[1].strip().lstrip("&").strip('"') if m else default


def ref(path, n, snippet):
    line = source(path).splitlines()[n - 1].split("#", 1)[0]
    if snippet not in line:
        near = [i for i, s in enumerate(source(path).splitlines(), 1) if abs(i - n) <= 5 and snippet in s.split("#", 1)[0]]
        if len(near) != 1:
            raise ValueError(f"근거 위치 재확인 {path}:{n} {line}")
        n = near[0]
    return f"{path}:{n}"


def ids(path):
    table = dict((id_, file) for file, id_ in re.findall(
        r'\[ext_resource type="Resource" path="res://(data/skills/[^"]+\.tres)" id="([^"]+)"\]', source(path)))
    return [table[key] for key in re.findall(r'ExtResource\("([^"]+)"\)', field(path, "skills").split("](")[1])]


def enum_map():
    kinds = {}
    n = -1
    for entry in re.search(r"enum Kind \{([^}]+)\}", source(SD))[1].split(","):
        label, _, num = entry.strip().partition("=")
        n = int(num) if num else n + 1
        kinds[n] = label.strip()
    return kinds


def model_route(model, key):
    variants = re.search(r"(?ms)^cast_variants = (\{.*?^\})", source(model))
    mapping = json.loads(variants[1]) if variants else {}
    return mapping.get(key, field(model, "cast_clip") or "cast")


def route(path, kind, model):
    anim = field(path, "anim")
    refs, note = [], ""
    speed = float(field(path, "anim_speed", "1.0"))
    choose = {"ARC": 1603, "DASH": 1669, "LEAP": 1671, "WHIRL": 1627, "STORM": 1524,
              "FLURRY": 1601, "TALISMAN": 1598, "BLINK": 1673, "HIDE": 1677,
              "SUMMON": 1686, "GENERAL": 1679, "CLONE": 1689, "SCARECROW": 1682,
              "BIND": 1684, "GWISAE": 1692}
    weather = {"GUST", "SHOWER", "FOG", "WATERSPOUT", "STORM_CALL"}
    line = 1675 if kind in weather else choose[kind]
    refs.append(ref(PC, line, "SkillDef.Kind." + kind))
    if kind in {"ARC", "DASH", "LEAP", "WHIRL"}:
        refs += [ref(BA, {"ARC": 54, "DASH": 84, "LEAP": 151, "WHIRL": 54}[kind], "c._swing(true, s"),
                 ref(PC, 664, "v.play_skill(skill_def.anim")]
        return [anim], "검술", speed, refs, note
    if kind == "GWISAE":
        move = field(path, "gw_move")
        case = re.search(r'(?m)^\t\t&"' + move + r'":', source(GA)[source(GA).index("static func cast("):])
        if not case:
            raise ValueError("동작 분기 없음 " + move)
        start = source(GA).index("static func cast(") + case.start()
        refs.append(ref(GA, source(GA)[:start].count("\n") + 1, '&"' + move + '"'))
        swing = {"kkaekki": 542, "heavy": 561, "sal_dagger": 477, "fan": 479, "bounce": 481, "net": 489,
                 "nape": 764, "curtain": 572, "night": 504, "finale": 510}
        motion = {"roll": 695, "stealth": 485, "shout": 487, "mark": 494, "ring": 507}
        if move in swing:
            refs += [ref(GA, swing[move], "c._swing(true, s)"), ref(PC, 664, "v.play_skill(skill_def.anim")]
        else:
            refs += [ref(GA, motion[move], "_motion(c, s)"), ref(GA, 520, "v.play_skill(s.anim")]
        if move in ("night", "finale", "ring"):
            note = "몸 클립과 별도 타이머로 추가 판정"
        return [anim], "귀새 " + move, speed, refs, note
    if kind == "STORM":
        refs.append(ref(BA, 237, "v.play_swing_loop(s.anim"))
        return [anim], "칼바람 반복", None, refs, "바퀴 시간에 맞춰 동적으로 재생"
    if kind == "FLURRY":
        refs += [ref(PC, 1313, "s.tier_hit_count"), ref(PC, 1328, "play_flurry_step"), ref(AV, 1809, "step % 3"), ref(AV, 1828, "model.flurry_finisher")]
        cycle = json.loads(re.search(r'else (\[.*?\])\[step % 3\]', source(AV))[1])
        last = field(model, "flurry_finisher")
        hits = map(int, re.findall(r"\d+", field(path, "tier_hits").split("(")[1]))
        sequences = [[cycle[i % len(cycle)] for i in range(n - 1)] + [last] for n in hits]
        return [c for c in cycle + [last] if any(c in run for run in sequences)], "연속 베기", None, refs, " / ".join(" → ".join(run) for run in sequences)
    if kind == "BLINK":
        refs += [ref(BA, 335, "blink_to"), ref(BA, 337, ".blink(")]
        return [], "코드 연출", None, refs, "순간 이동과 먹빛 흐림"
    if kind == "HIDE":
        refs += [ref(SH, 86, "hide_body"), ref(SH, 94, "SCROLL.spawn"), ref(SH, 121, "blink_to")]
        return [], "코드 연출", None, refs, "몸 숨김 후 족자 출입과 위치 이동"
    if kind in weather:
        refs += [ref(PC, 1676, "_cast_weather"), ref(SC, 225, 'v.cast_clip("sky")')]
        variant = "sky"
    elif kind == "TALISMAN":
        payload = re.search(r'talisman_payload = ExtResource\("([^"]+)"\)', source(path))[1]
        item = re.search(r'path="res://([^"]+)" id="' + payload + '"', source(path))[1]
        variant = "sky" if field(item, "talisman_element") == "lightning" else ""
        refs += [ref(PC, 1600, "_start_talisman"), item, ref(SC, 80, "def.talisman_element")]
    elif kind in {"GENERAL", "SUMMON", "CLONE"}:
        refs += [ref(PC, line + 1, "_cast_ground_motion()"), ref(BA, 20, 'v.cast_clip("ground")')]
        variant = "ground"
    elif kind in {"BIND", "SCARECROW"}:
        refs += [ref(EX, 85 if kind == "BIND" else 46, "ground_cast(c,"), ref(EX, 26, 'v.cast_clip("ground")')]
        variant = "ground"
    else:
        raise ValueError(kind)
    refs += [ref(AV, 694, "cast_clip_for"), ref(MD, 156, "cast_variants.get"), ref(PC, 718, "cast_speed")]
    return [model_route(model, variant)], "시전 " + variant, float(field(model, "cast_speed", "1.0")), refs, note


def main():
    rows, passive, extras, notes, trees = [], [], [], {}, {}
    ref(SD, 276, "kind == Kind.PASSIVE")
    kinds = enum_map()
    old = json.loads(source("@doho_v5.json"))
    legacy = {r["id"].removeprefix("v5/"): r["clip"] for r in old}
    for actor in ("doho", "gwisae"):
        model = "data/models/" + actor + ".tres"
        trees[actor] = field("data/classes/" + actor + ".tres", "skill_tree_path").removeprefix("res://")
        actual = json.loads(source("@" + actor + ".model.json"))
        clips = actual["clips"]
        if actual["id"] != actor:
            raise ValueError(actor)

        def record(sid, title, kind, route_info):
            names, method, speed, refs, note = route_info
            missing = [n for n in names if n not in clips or clips[n]["length"] <= 0]
            invalid = [n for n in names if n in clips and (clips[n]["invalid"] or clips[n]["bad_targets"])]
            return {"model": actor, "id": sid, "title": title, "kind": kind, "method": method, "clips": names,
                    "speed": speed, "missing": missing, "invalid": invalid, "evidence": refs, "note": note,
                    "status": "클립 없음" if missing else "대상 확인" if invalid else "연결" if names else "코드 연출"}

        for path in ids(trees[actor]):
            sid, title = field(path, "id"), field(path, "display_name")
            kind = kinds[int(field(path, "kind", "0"))]
            if kind == "PASSIVE":
                passive.append({"model": actor, "id": sid, "title": title, "path": path,
                                "playable": field(path, "playable", "true") == "true"})
                continue
            r = record(sid, title, kind, route(path, kind, model))
            r.update(path=path, declared_anim=field(path, "anim"), playable=field(path, "playable", "true") == "true")
            if actor == "doho":
                r["legacy_clip"] = legacy.get(sid)
            rows.append(r)
        extras.append(record("normal", "기본 공격", "일반", (actual["chain"], "평타 순환", None,
                             [model, ref(AV, 366, "def.attack_chain")], "공격 속도에 따라 재생")))
        item_note = "귀새는 기본 cast가 없어 play_skill이 -1을 반환한다. " if actor == "gwisae" else ""
        extras.append(record("town_portal", "귀환부", "아이템", ([field(model, "cast_clip") or "cast"], "공용 귀환부", 1.0,
                      [ref(WORLD, 778, "v.model.cast_clip"), ref(WORLD, 779, "clampf(v.play_skill"), ref(AV, 1585, "return -1.0")],
                      item_note + "시전 대기만 0~0.3초로 제한하고 문을 연다.")))
        extras.append(record("bag_lightning", "가방 벽력부", "아이템",
                     ([model_route(model, "sky")], "가방 → 벽력부", float(field(model, "cast_speed", "1")),
                      [ref("ui/talisman_target.gd", 100, "throw_bag_talisman"), ref(SC, 26, "lightning"), ref(SC, 80, "v.cast_clip"),
                       ref(AV, 697, "else \"cast\""), ref(AV, 1585, "return -1.0"), ref(SC, 86, "v.on_impact"), ref(AV, 1659, "cb.call()")],
                      item_note + "지연이 0 이하이면 즉시 부적 발동 콜백을 부른다.")))
        if actor == "gwisae":
            extras.append(record("stance", "탈 교체", "태세", (["mask_swap"], "상체 겹", 1.0,
                          [ref(GA, 178, 'play_upper("mask_swap")'), ref(model, 111, "upper_clips")], "전신 스킬과 동일한 클립을 상체에만 적용")))
        linked = {name for r in rows + extras if r["model"] == actor for name in r["clips"]}
        notes[actor] = {"covered_model_clips": sorted(linked & set(clips)),
                        "outside_cast_and_inputs": sorted(set(clips) - linked)}

    skills = [r for r in rows if r["model"] == "doho"]
    summary = {"active_by_model": {a: sum(r["model"] == a for r in rows) for a in trees},
               "passive_by_model": {a: sum(r["model"] == a for r in passive) for a in trees},
               "active_with_clips": sum(bool(r["clips"]) for r in rows),
               "code_only": [r["id"] for r in rows if not r["clips"]],
               "unavailable_active": [r["id"] for r in rows if not r["playable"]],
               "active_errors": [r["id"] for r in rows if r["missing"] or r["invalid"]],
               "doho_legacy_rows": len(old), "doho_legacy_active": sum(r["id"] in legacy for r in skills),
               "doho_legacy_missing_clip_rows": [r["id"] for r in skills if r["clips"] and r["id"] not in legacy],
               "doho_legacy_partial": [r["id"] for r in skills if r["id"] in legacy and set(r["clips"]) != {legacy[r["id"]]}],
               "distinct_item_clips_missing": sorted({r["model"] + "/" + name for r in extras for name in r["missing"]}),
               "extra_input_missing": [r["model"] + "/" + r["id"] for r in extras if r["missing"]]}
    audit = {"summary": summary, "trees": trees, "active": rows, "other_inputs": extras, "passive": passive,
             "clip_sets": notes, "input_sha256": inputs, "method": [
             "캐릭터별 트리의 skills 배열을 따라가고 SkillDef.Kind와 실제 분기문을 대조했다. 근거 구문을 해당 행 전후 5줄에서 확인할 수 없으면 다시 확인하도록 중단한다.",
             "기존 doho_v5.json은 도호의 평타와 귀환부까지 포함한다. 매핑은 이 파일과 독립적으로 구했다. @는 보고서 data 폴더에서 읽은 자료다.",
             "doho.model.json·gwisae.model.json의 clips와 이름·길이·대상 상태만 비교했다. 엔진 재실행 및 판정 시각·실제 명중 검사는 하지 않았다.",
             "공용 아이템은 입력 조건을 만족한 경우의 호출 경로다. 클립 부재와 효과 발동 실패는 다르다. 옛 벨트 투척은 actors/player_combat.gd:1922~1923에서 비활성이다.",
             "outside_cast_and_inputs에는 이동, 피격, 사망, 후보도 있다. 목록 자체가 미사용 판정은 아니다. 숫자 없는 재생 배율은 입력별 동적 속도 또는 코드 연출이다."]}
    (OUT / "spell_routes.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (OUT / "spell_routes.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["몸", "분류", "이름", "ID", "실행 갈래", "동작", "판정", "기존 도호 검사", "비고", "근거"])
        for r in rows + extras:
            w.writerow([r["model"], r["kind"], r["title"], r["id"], r["method"], " · ".join(r["clips"]), r["status"],
                        r.get("legacy_clip", ""), r["note"], " · ".join(([r["path"]] if "path" in r else []) + r["evidence"])])
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["active_errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
