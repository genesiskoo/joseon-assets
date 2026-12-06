# 워크플로 결과(wf_result.json) → 시범 계획 pilot.json + 노트 장부
import json, re, sys
from pathlib import Path
ROOT = Path(r"C:\workspace\joseon")
sys.path.insert(0, str(ROOT / "tools"))
import voice_batch as vb
S = Path(__file__).parent
d = json.load(open(S / "wf_result.json", encoding="utf-8"))
voices, _ = vb.casting(ROOT)
rows = {r["id"]: r for r in vb.parse_dialogues(ROOT, voices)[0]}
items, problems = [], []

def ctx(i):
    r = rows[i]
    return {"previous_text": r["previous_text"], "next_text": r["next_text"]}

def add(key, group, i, variant, speaker, text, stability=None, context=True, current=False):
    item = {"key": key, "group": group, "id": i, "variant": variant, "speaker": speaker, "text": text}
    if current:
        item["current"] = True
    else:
        if stability is not None:
            item["stability"] = stability
        item.update(ctx(i) if context else {"previous_text": "", "next_text": ""})
    items.append(item)

# 1) 세 장면
TWO = {"EV_JUMO_RETURN_SLIP", "EV_JUMO_RETURN_FAREWELL", "EV_JUMO_RETURN_BERRY_JUMO", "NPC_SHAMAN_HEUK_3"}
for s in d["scenes"]:
    for l in s["final"]["lines"]:
        r = rows.get(l["id"])
        if not r:
            problems.append("대본에 없음 " + l["id"]); continue
        if r["speaker"] != l["speaker"] or r["text"] != l["text"]:
            problems.append(f"글/화자 다름 {l['id']}: {r['text']} / {l['text']}")
        if vb.plain(vb.spoken_text(l["engine_text"])) != vb.plain(r["text"]):
            problems.append("낱말 다름 " + l["id"] + " " + l["engine_text"])
        g = "1scene." + s["key"]
        add(f"{s['key']}.{l['id']}.now", g, l["id"], "current", l["speaker"], "", current=True)
        add(f"{s['key']}.{l['id']}.new", g, l["id"], "new", l["speaker"], l["engine_text"], l["stability"])
        if l["id"] in TWO:
            add(f"{s['key']}.{l['id']}.new2", "2take2", l["id"], "new2", l["speaker"], l["engine_text"], l["stability"])

# 2) 말끝 읽기 표기 — 다섯 줄 × A·B (연기 태그 없음 · 안정 0.5 · 앞뒤 글 지금 그대로)
SAY = ["EV_JUMO_RETURN_1", "EV_JUMO_RETURN_SLIP", "NPC_JUMO_SEED_1", "NPC_JUMO_NEWS1_HEUK", "EV_ENDING_1B"]
say = {l["id"]: l for l in d["say"]["lines"]}
for i in SAY:
    l = say[i]
    if rows[i]["text"] != l["text"]:
        problems.append("say 글 다름 " + i)
    add(f"say.{i}.now", "3say", i, "current", l["speaker"], "", current=True)
    add(f"say.{i}.a", "3say", i, "say_a", l["speaker"], l["say_a"])
    add(f"say.{i}.b", "3say", i, "say_b", l["speaker"], l["say_b"])

# 3) 태그 표 — 열 태그 × 주모·촌장 (앞뒤 글 없음 · 안정 0.5 · 기준도 같은 조건으로 새로)
TAGS = ["[low]", "[quietly]", "[slowly]", "[quickly]", "[gentle]", "[resigned]", "[sighs]", "[pause]"]
SENT = {s["speaker"]: s for s in d["tags"]["sentences"] if s["speaker"] in ("jumo", "elder")}
PAUSE = {"jumo": "그 불씨, [pause] 어디 좀 보여 주시우.", "elder": "못골 장터가 닫힌 지 [pause] 석 달이오."}
for sp, s in SENT.items():
    if rows[s["id"]]["text"] != s["text"]:
        problems.append("tag 글 다름 " + s["id"])
    add(f"tag.{sp}.base", "4tag", s["id"], "base", sp, s["text"], context=False)
    for t in TAGS:
        name = re.sub(r"[^a-z]", "", t)
        text = PAUSE[sp] if t == "[pause]" else t + " " + s["text"]
        add(f"tag.{sp}.{name}", "4tag", s["id"], "tag:" + t, sp, text, context=False)

print("\n".join(problems) or "문제 없음")
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
json.dump({"card": 1487, "items": items}, open(out / "pilot.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
notes = {"card": 1487, "why": "연기 지시 시범(#1487) — 세 장면 연기 노트 + 엔진 지시(작성 → 검수 두 렌즈 → 고침) · 태그 후보 · 말끝 읽기 표기 후보 · ElevenLabs 문서 조사. 정본 틀 = docs/design/voice_direction_plan_2026-12-06.md",
         "scenes": [{"key": s["key"], **s["final"]} for s in d["scenes"]], "tags": d["tags"], "say": d["say"],
         }
json.dump(notes, open(ROOT / "docs/design/voice_direction_pilot_1487.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print(len(items), "항목")
