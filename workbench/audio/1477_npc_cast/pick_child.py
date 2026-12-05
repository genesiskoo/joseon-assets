"""달래 더 어린 목소리 후보 — 전 언어 공유 라이브러리에서 아이 결(이름·설명) 찾기 + 한국어 지원 여부. 조회만."""
import json, os, re, sys, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))


def load_key():
    for env in (r"C:\workspace\joseon\.claude\worktrees\1477-npc-voice\.env", r"C:\workspace\joseon\.env"):
        if os.path.exists(env):
            for line in open(env, encoding="utf-8"):
                if line.startswith("ELEVENLABS_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("키 없음")


def get(path, key):
    req = urllib.request.Request("https://api.elevenlabs.io/v1" + path, headers={"xi-api-key": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


key = load_key()
found = {}
for term in ("child", "kid", "little girl", "young girl", "girl", "어린이", "아이", "소녀", "꼬마", "anime girl", "loli", "childlike", "children"):
    for extra in ({"language": "ko"}, {}):
        page = 0
        while page < 3:
            q = urllib.parse.urlencode({"search": term, "gender": "female", "page_size": 100, "page": page, **extra})
            try:
                d = get("/shared-voices?" + q, key)
            except Exception as e:
                print("ERR", term, e)
                break
            for v in d.get("voices", []):
                found[v["voice_id"]] = v
            if not d.get("has_more"):
                break
            page += 1
print("found", len(found))
kid = re.compile(r"child|kid|little|girl|어린|아이|소녀|꼬마|초등|유아|toddler|year[- ]old|loli|anime", re.I)
rows = []
for v in found.values():
    t = " ".join(str(v.get(k, "")) for k in ("name", "description", "descriptive", "use_case"))
    if not kid.search(t):
        continue
    langs = {x.get("language") for x in (v.get("verified_languages") or [])} | {v.get("language")}
    rows.append((("ko" in langs), v.get("usage_character_count_1y") or 0, v, sorted(x for x in langs if x)))
rows.sort(key=lambda r: (-r[0], -r[1]))
json.dump([r[2] for r in rows], open(os.path.join(HERE, "child_candidates.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for ko, use, v, langs in rows[:60]:
    print("%s | ko=%s main=%s | %s | %s/%s | %s | use1y=%s | %s" % (
        v["voice_id"], ko, v.get("language"), v.get("name", "").strip()[:38], v.get("age"), v.get("descriptive"), v.get("category"), use,
        (v.get("description") or "").replace("\n", " ")[:170]))
