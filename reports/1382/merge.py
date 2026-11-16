# -*- coding: utf-8 -*-
"""glb_audit.json + 쓰임 표(게임 크기) + git 이력 + 임포트 설정 → 표(markdown · json). 읽기 전용."""
import json, re, os, sys, math, glob
sys.stdout.reconfigure(encoding="utf-8")
ROOT = "C:/workspace/joseon"
HERE = os.path.dirname(os.path.abspath(__file__))
PPU = {"720p": 65.45, "1080p": 98.18, "1440p": 130.9}   # 세로 화소 ÷ ortho 11

d = json.load(open(os.path.join(HERE, "glb_audit.json"), encoding="utf-8"))
by = {}
for r in d:
    rel = r["path"].split("assets/models/")[1]
    r["rel"] = rel
    by[rel] = r

uses = {}   # rel -> [(어디, 축, 값)]


def add(rel, where, axis, val):
    uses.setdefault(rel, []).append((where, axis, val))


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


# 1) 들판 PropMeshes — Godot가 찍어 준 게임 메시 상자
for line in open(os.path.join(HERE, "fit_dump.txt"), encoding="utf-8"):
    p = line.strip().split("|")
    if len(p) < 5:
        continue
    kind, path, mode, sz = p[0], p[1], p[2], [float(v) for v in p[3].split(",")]
    add(path.split("assets/models/")[1], "들판 PropMeshes:" + kind, "gamebox", sz)

# 2) field_builder SITE_GLB · town_dressing 표
for f, tag in (("world/field_builder.gd", "들판 자리"), ("world/town_dressing.gd", "못골")):
    for m in re.finditer(r'"(\w+)": \["res://assets/models/([\w/]+\.glb)", "(\w)", ([\d.]+)', read(f)):
        add(m.group(2), "%s:%s" % (tag, m.group(1)), m.group(3), float(m.group(4)))

# 3) room_props
src = read("world/room_props.gd")
for m in re.finditer(r'&"(\w+)": \["(\w+\.glb)", ([\d.]+)', src):
    add("props/dungeon_132/" + m.group(2), "던전 대표 방:" + m.group(1), "mul", float(m.group(3)))
for m in re.finditer(r'&"(\w+)": \["res://assets/models/([\w/]+\.glb)", ([\d.]+)', src):
    add(m.group(2), "던전 뭉치:" + m.group(1), "mul", float(m.group(3)))

# 4) 손으로 옮긴 것 (코드 상수 — 보고서에 줄 번호)
MAN = [
    ("props/onggi_jar.glb", "못골 항아리", "h", 0.6), ("props/wood_crate.glb", "못골 궤짝", "w", 0.8),
    ("props/village_lantern.glb", "못골 등롱", "h", 0.75), ("props/jumak_lantern.glb", "주막 주등", "h", 0.85),
    ("props/market_stall.glb", "못골 좌판", "w", 2.6), ("props/lantern_post.glb", "못골 등롱 기둥", "h", 2.7),
    ("props/fire_pit.glb", "못골 화톳불", "w", 1.6), ("props/shrine_tree.glb", "못골 신목", "h", 5.6),
    ("props/jangseung.glb", "못골 장승", "h", 2.5), ("props/brush_fence.glb", "못골 울", "w", 2.4),
    ("buildings/well.glb", "못골 우물", "w", 2.0), ("props/town_sealed_threshold.glb", "봉밀굴 문턱", "mul", 1.0),
    ("props/bent_pine.glb", "못골 소나무", "h", 4.4), ("props/chimney.glb", "못골 굴뚝", "h", 2.0),
    ("props/drying_line.glb", "못골 빨랫줄", "w", 2.1), ("props/seal_post.glb", "못골 금줄", "w", 1.5),
    ("props/plank_bridge.glb", "못골 널다리", "w", 2.7), ("props/rock_outcrop.glb", "못골 바위(추정 폭 2.0)", "w", 2.0),
    ("props/river_stones.glb", "못골 잔돌(추정 폭 0.8)", "w", 0.8), ("props/stone_wall.glb", "못골 돌담(추정 토막 2.0)", "w", 2.0),
    ("buildings/choga.glb", "못골 초가(추정 처마 폭 6)", "w", 6.0), ("buildings/giwa.glb", "못골 기와집(추정 처마 폭 7)", "w", 7.0),
    ("buildings/jumak.glb", "못골 주막(추정 처마 폭 8)", "w", 8.0),
    ("props/bandaji.glb", "반닫이(추정 폭 1.2)", "w", 1.2), ("props/wooden_platform.glb", "주모 목로", "w", 1.3),
    ("props/away_sign.glb", "팻말", "h", 0.95), ("props/cold_cup.glb", "사발", "w", 0.15),
    ("props/wall_torch.glb", "던전 횃불 받침(추정 0.5)", "h", 0.5), ("props/cairn.glb", "서낭단 돌탑(추정 1.35)", "h", 1.35),
    ("props/sotdae.glb", "서낭단 솟대(추정 3.4)", "h", 3.4), ("props/soup_cauldron.glb", "국솥(추정 0.8)", "w", 0.8),
    ("props/roof_tile_bundle.glb", "기와 묶음(추정 0.8)", "w", 0.8),
    ("tilekit_stone/floor.glb", "석실 바닥 1칸", "w", 1.0), ("tilekit_stone/wall.glb", "석실 벽 1×2", "h", 2.0),
    ("tilekit_cave/floor.glb", "동굴 바닥 1칸", "w", 1.0), ("tilekit_cave/wall.glb", "동굴 벽 1×2", "h", 2.0),
    ("tilekit_stone/stairs_down.glb", "계단 1칸", "w", 1.0), ("tilekit_stone/stairs_up.glb", "계단 1칸", "w", 1.0),
]
for rel, where, axis, val in MAN:
    add(rel, where, axis, val)

# 5) 드랍 모델(data/items) — 크기 표 없음
for f in glob.glob(os.path.join(ROOT, "data/items/*.tres")) + glob.glob(os.path.join(ROOT, "data/talismans/*.tres")):
    for m in re.finditer(r'res://assets/models/([\w/]+\.glb)', open(f, encoding="utf-8").read()):
        add(m.group(1), "드랍:" + os.path.basename(f)[:-5], "drop", 0.0)
for m in re.finditer(r'res://assets/models/([\w/]+\.glb)', read("world/floor_item.gd")):
    add(m.group(1), "드랍(바닥 물건 기본)", "drop", 0.0)

# 텍스처 임포트 — 가장 긴 줄기에 붙인다
stems = sorted(by.keys(), key=lambda k: -len(k))
tex_imports = {}
for sub in ("props", "props/dungeon_132", "buildings", "tilekit_cave", "tilekit_stone"):
    for f in glob.glob(os.path.join(ROOT, "assets/models", sub, "*.import")):
        base = os.path.basename(f)
        if base.endswith(".glb.import"):
            continue
        txt = open(f, encoding="utf-8").read()
        mm = re.search(r"mipmaps/generate=(\w+)", txt)
        cm = re.search(r"compress/mode=(\d)", txt)
        name = sub + "/" + base[:-7]
        for s in stems:
            if name.startswith(s[:-4] + "_"):
                tex_imports.setdefault(s, []).append((base[:-7], mm.group(1) if mm else "?", cm.group(1) if cm else "?"))
                break

hist = json.load(open(os.path.join(HERE, "glb_hist.json"), encoding="utf-8"))
TEX_ONLY = {"7bb3029b0", "c39ed4a1c", "3fe1bd2cb", "ef783dae5"}
GEN = {
    "#1138": "Meshy 바이블 뒤", "#1072": "Meshy 바이블 뒤", "#1080": "Meshy 바이블 뒤", "#1071": "Meshy 바이블 뒤", "#952": "Meshy 바이블 뒤",
    "#1065": "Meshy 바이블 뒤", "#1012": "Meshy 바이블 뒤", "#1010": "Meshy 바이블 뒤", "#818": "Meshy 바이블 뒤", "#817": "Meshy 바이블 뒤",
    "#951": "Tripo 큰 소품", "#814": "Tripo 큰 소품",
    "#715": "Meshy 바이블 전", "#533": "Meshy 바이블 전(자름)", "#132": "Meshy 바이블 전(#132)", "#514": "Meshy 바이블 전(#514)",
    "#394": "Meshy 바이블 전", "#321": "Meshy 바이블 전", "#317": "Meshy 바이블 전", "#316": "Meshy 바이블 전",
    "#313": "Meshy 바이블 전(remesh 다시 굽기)", "#277": "Meshy 바이블 전(Blender 감량)", "#85": "Meshy-5 드랍", "#13": "초기 소품(#13)",
    "#443": "코드 타일킷", "#192": "코드 타일킷", "#4": "코드 타일킷", "art": "코드 타일킷", "#557": "Hunyuan3D",
}


def gen_of(rel):
    h = hist.get("assets/models/" + rel, [])
    geo = [c for c in h if c[0] not in TEX_ONLY]
    if not geo:
        geo = h
    if not geo:
        return ("?", "?", "?")
    c = geo[0]   # 가장 최근
    m = re.search(r"\((#\d+|art)\)", c[2])
    card = m.group(1) if m else "?"
    return (card, c[1], GEN.get(card, "?"))


rows = []
for rel, r in sorted(by.items()):
    nat = r["size"]
    best = None
    names = []
    for where, axis, val in uses.get(rel, []):
        names.append(where)
        if axis == "drop":
            continue
        if axis == "h":
            s = val / nat[1]; aniso = 1.0
        elif axis == "w":
            s = val / max(nat[0], nat[2]); aniso = 1.0
        elif axis == "mul":
            s = val; aniso = 1.0
        else:   # gamebox
            g = val
            sy = g[1] / nat[1]
            sh = math.sqrt((g[0] * g[2]) / max(nat[0] * nat[2], 1e-9))
            s = (sy * sh * sh) ** (1.0 / 3.0)
            # 축마다 배율 — 돌림 90°가 있을 수 있어 가로 두 축은 큰 것끼리·작은 것끼리 짝짓는다
            gh = sorted([g[0], g[2]]); nh = sorted([nat[0], nat[2]])
            ax = [gh[0] / max(nh[0], 1e-9), gh[1] / max(nh[1], 1e-9), sy]
            aniso = max(ax) / max(min(ax), 1e-9)
        long_game = max(nat) * s
        if best is None or s > best[0]:
            best = (s, aniso, where, long_game)
    card, date, gen = gen_of(rel)
    ti = tex_imports.get(rel, [])
    alb = [t for t in ti if not re.search(r"orm|normal|glow|emis|rough|metal", t[0], re.I)]
    mip_off = [t[0] for t in alb if t[1] == "false"]
    row = dict(rel=rel, tris=r["tris"], verts=r["verts"], mats=r["mats"], tex=r["tex"][0] if r["tex"] else None, ntex=len(r["tex"]),
               ds=all(r["double_sided"]) if r["double_sided"] else None, alpha=",".join(sorted(set(r["alpha"]))),
               comps=r["comps"], ecomps=r["ecomps"], tpe=r["tris_per_ecomp"], esmall=r["esmall_comps"], esmall_area=r["esmall_area_frac"],
               emid_area=r["emid_area_frac"], open=r["open_edge_frac"], nonman=r["nonmanifold_edge_frac"], largest=r["elargest_tri_frac"],
               nat=nat, dens_nat=r.get("texel_per_unit_native_mean"), uv_fill=r["uv_fill"], tri_edge=r["tri_edge_median"],
               card=card, date=date, gen=gen, uses=names, mip_off=bool(mip_off), mip_known=bool(alb),
               normal=r["normal_map"], orm=r["orm_map"], Lstd=r.get("albedo_L_std"), Lmean=r.get("albedo_L_mean"), sat=r.get("albedo_sat_mean"))
    if best:
        s, aniso, where, long_game = best
        row.update(scale=s, aniso=aniso, main_use=where, long_game=long_game)
        if row["dens_nat"]:
            dg = row["dens_nat"] / s
            row["dens_game"] = dg
            for k, v in PPU.items():
                row["x_" + k] = dg / v
        row["tri_px_720"] = r["tri_edge_median"] * s * PPU["720p"]
        row["tri_px_1440"] = r["tri_edge_median"] * s * PPU["1440p"]
    # 분류
    flag = ""
    if r["ecomps"] >= 100 and r["tris_per_ecomp"] <= 25:
        flag = "A 낱 조각"
    elif r["open_edge_frac"] >= 0.15:
        flag = "B 솔기 터짐"
    elif r["ecomps"] >= 100 or r["open_edge_frac"] >= 0.10:
        flag = "C 일부 낱 판"
    row["flag"] = flag
    row["used"] = bool(names)
    rows.append(row)

json.dump(rows, open(os.path.join(HERE, "merged.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- 출력 ----------
def f(v, n=1):
    return "—" if v is None else ("%.*f" % (n, v))


order = {"A 낱 조각": 0, "B 솔기 터짐": 1, "C 일부 낱 판": 2, "": 3}
rows.sort(key=lambda r: (order[r["flag"]], -r["open"], -r["tris"]))
out = []
out.append("| 파일 | 쓰임(가장 크게 서는 자리) | 묶음 | 삼각형 | 정점 | 재질 | 텍스처 | 양면 | 변 덩이 | 덩이당 △ | 열린 변 | 게임 긴 변 | 배율 | 축 늘림 | 텍셀/유닛(게임) | ÷720p·1080p·1440p 화소 | △ 변(720p·1440p 화소) | 밉맵 | 표시 |")
out.append("|---|---|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|")
for r in rows:
    if not r["used"]:
        continue
    env_use = [u for u in r["uses"] if not u.startswith("드랍")]
    if not env_use:
        continue
    tex = "%d" % r["tex"][0] if r["tex"] else "없음"
    out.append("| %s | %s%s | %s %s | %d | %d | %d | %s | %s | %d | %s | %d%% | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        r["rel"].replace("props/", ""), r.get("main_use", "—"), (" 외 %d" % (len(env_use) - 1)) if len(env_use) > 1 else "", r["card"], r["gen"],
        r["tris"], r["verts"], r["mats"], tex, "양면" if r["ds"] else "한 면", r["ecomps"], f(r["tpe"]), round(r["open"] * 100),
        f(r.get("long_game"), 2), f(r.get("scale"), 2), f(r.get("aniso"), 2), f(r.get("dens_game"), 0),
        " · ".join(f(r.get("x_" + k), 2) for k in PPU) if r.get("dens_game") else "—",
        "%s · %s" % (f(r.get("tri_px_720"), 1), f(r.get("tri_px_1440"), 1)) if r.get("tri_px_720") else "—",
        "꺼짐" if r["mip_off"] else ("켬" if r["mip_known"] else "?"), r["flag"]))
open(os.path.join(HERE, "table_env.md"), "w", encoding="utf-8").write("\n".join(out))

# 요약
env = [r for r in rows if r["used"] and any(not u.startswith("드랍") for u in r["uses"])]
unused = [r["rel"] for r in rows if not r["used"]]
drops = [r for r in rows if r["used"] and all(u.startswith("드랍") for u in r["uses"])]
print("전체 GLB", len(rows), "환경 쓰임", len(env), "드랍만", len(drops), "참조 없음", len(unused))
print("참조 없음:", unused)
gens = {}
for r in env:
    g = gens.setdefault(r["gen"], dict(n=0, A=0, B=0, C=0, mip_off=0, open=[], tris=[], over5k=0, single=0))
    g["n"] += 1
    g["A"] += r["flag"].startswith("A"); g["B"] += r["flag"].startswith("B"); g["C"] += r["flag"].startswith("C")
    g["mip_off"] += r["mip_off"]; g["open"].append(r["open"]); g["tris"].append(r["tris"]); g["over5k"] += r["tris"] > 5000
    g["single"] += (r["ds"] is False)
print("\n| 묶음(세대) | 개수 | A 낱 조각 | B 솔기 터짐 | C | 열린 변 중앙값 | 삼각형 중앙값 | 5,000 넘음 | 한 면 재질 | 밉맵 꺼짐 |")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
import statistics as st
for k, g in sorted(gens.items(), key=lambda kv: -kv[1]["n"]):
    print("| %s | %d | %d | %d | %d | %d%% | %d | %d | %d | %d |" % (k, g["n"], g["A"], g["B"], g["C"], round(st.median(g["open"]) * 100), st.median(g["tris"]), g["over5k"], g["single"], g["mip_off"]))
print("\n환경 밉맵 꺼짐:", sum(r["mip_off"] for r in env), "/", len(env), " 드랍 밉맵 꺼짐:", sum(r["mip_off"] for r in drops), "/", len(drops))
xs = [r["x_1080p"] for r in env if r.get("x_1080p")]
print("텍셀 밀도 ÷ 1080p 화소: 중앙값 %.2f · 10%% %.2f · 90%% %.2f · n=%d" % (st.median(xs), sorted(xs)[len(xs) // 10], sorted(xs)[len(xs) * 9 // 10], len(xs)))
for k in PPU:
    v = [r["x_" + k] for r in env if r.get("x_" + k)]
    print(k, "중앙값 %.2f · <0.5(확대 2배↑ 흐림) %d · 0.5~1 %d · 1~2 %d · >2(밉 1단↑ 줄임) %d" % (st.median(v), sum(x < 0.5 for x in v), sum(0.5 <= x < 1 for x in v), sum(1 <= x < 2 for x in v), sum(x >= 2 for x in v)))
tp = [r["tri_px_720"] for r in env if r.get("tri_px_720")]
print("삼각형 변(720p 화소) 중앙값 %.1f · <2화소 %d · <4화소 %d / %d" % (st.median(tp), sum(x < 2 for x in tp), sum(x < 4 for x in tp), len(tp)))
tp = [r["tri_px_1440"] for r in env if r.get("tri_px_1440")]
print("삼각형 변(1440p 화소) 중앙값 %.1f · <2화소 %d · <4화소 %d / %d" % (st.median(tp), sum(x < 2 for x in tp), sum(x < 4 for x in tp), len(tp)))
an = [(r["rel"], round(r["aniso"], 2), r["main_use"]) for r in env if r.get("aniso", 1) >= 1.3]
print("축 늘림 ≥1.3:", sorted(an, key=lambda t: -t[1]))
print("\nA:", [(r["rel"], r["card"], r["ecomps"], r["tpe"], round(r["open"], 2), "양면" if r["ds"] else "한 면", r.get("main_use")) for r in rows if r["flag"].startswith("A")])
print("\nB:", [(r["rel"], r["card"], r["ecomps"], r["tpe"], round(r["open"], 2), "양면" if r["ds"] else "한 면", r.get("main_use")) for r in rows if r["flag"].startswith("B")])
print("\nC:", [(r["rel"], r["card"], r["ecomps"], r["tpe"], round(r["open"], 2), "양면" if r["ds"] else "한 면", r.get("main_use")) for r in rows if r["flag"].startswith("C")])
print("\n재질 여럿:", [(r["rel"], r["mats"]) for r in rows if r["mats"] > 1])
print("알파:", set(r["alpha"] for r in rows))
print("노멀맵 있음:", sum(r["normal"] for r in env), " ORM 있음:", sum(r["orm"] for r in env), "/", len(env))
