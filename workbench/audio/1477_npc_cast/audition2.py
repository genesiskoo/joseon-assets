"""#1477 달래 2차 오디션 — 더 어린 목소리. 라이브러리 아이 캐릭터 넷(D~G) + Voice Design 「열 살 여자아이」 셋(H~J).
같은 대사 두 줄 · eleven_v4 · ko · 0.5/0.75. 이미 있는 파일은 건너뛴다. 키는 출력하지 않는다."""
import base64, json, os, sys, urllib.request, urllib.error
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = r"C:\workspace\joseon-assets\workbench\audio\1477_npc_cast\audition"
API = "https://api.elevenlabs.io/v1"
CHILD = {v["voice_id"]: v for v in json.load(open(os.path.join(HERE, "child_candidates.json"), encoding="utf-8"))}
LINES = ["도사예요? 진짜 도사? 아부지 기다려요. 갈 베러 나루에 갔는데 안 와요.",
         "아부지는요? 같이 안 왔어요? …그럼 이제 안 와요?"]
LIB = [("D", "Jr72SE8p9OcJmr8hyX0D"), ("E", "XJ2fW4ybq7HouelYYGcL"), ("F", "VD1if7jDVYtAKs4P0FIY"), ("G", "zndmYEEoWWxRYyEL2ZZY")]
DESIGN_TEXT = ("도사예요? 진짜 도사? 아부지 기다려요. 갈 베러 나루에 갔는데 안 와요. 주모 아줌마가 밥은 줘요. "
               "근데 아부지 오면 같이 먹을 거라서, 조금만 먹었어요. 아부지는요? 같이 안 왔어요? …그럼 이제 안 와요?")
DESIGNS = [
    ("H", "조용한 아이",
     "A ten-year-old Korean girl, native Korean speaker with a standard Seoul accent. A small, high, thin child's voice, "
     "slightly breathy and shy. She speaks plainly and artlessly like a real child, not an adult actress imitating a child. "
     "Quiet, earnest and a little lonely; not cartoonish, not bubbly. Clean close-mic studio recording, no background noise."),
    ("I", "밝은 아이",
     "A nine-year-old Korean girl, native Korean speaker with a standard Seoul accent. A high, clear, bright child's voice with "
     "small lungs and short breaths. Curious and talkative, asks questions quickly, innocent and direct. Sounds like a real "
     "elementary school child, never an adult woman. Natural, not a cartoon character. Clean studio recording."),
    ("J", "여린 아이",
     "An eleven-year-old Korean girl, native Korean speaker with a standard Seoul accent. A soft, light, very young girl's voice, "
     "a little timid and trembling, trying to be brave. Thin childlike timbre, gentle pace, sincere. Clearly a child, not a "
     "teenager or a grown woman. Realistic, intimate close-mic studio recording with no background noise."),
]


def load_key():
    for env in (r"C:\workspace\joseon\.claude\worktrees\1477-npc-voice\.env", r"C:\workspace\joseon\.env"):
        if os.path.exists(env):
            for line in open(env, encoding="utf-8"):
                if line.startswith("ELEVENLABS_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("키 없음")


def call(method, path, key, body=None, raw=False):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            b = r.read()
            return (r.status, b if raw else json.loads(b or b"{}"))
    except urllib.error.HTTPError as e:
        return (e.code, e.read().decode("utf-8", "replace")[:600])


def sub(key):
    s, d = call("GET", "/user/subscription", key)
    return d


def tts(key, vid, text, path):
    if os.path.exists(path):
        return True
    body = {"text": text, "model_id": "eleven_v4", "language_code": "ko",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
    s, b = call("POST", "/text-to-speech/%s?output_format=mp3_44100_128" % vid, key, body, raw=True)
    if s != 200:
        print("  ✗", os.path.basename(path), s, str(b)[:300])
        return False
    open(path, "wb").write(b)
    print("  ✓", os.path.basename(path), len(b))
    return True


def main():
    key = load_key()
    d0 = sub(key)
    before = d0["character_limit"] - d0["character_count"]
    print("잔여", before, "· 성우 칸", d0.get("voice_slots_used"), "/", d0.get("voice_limit"))
    mpath = os.path.join(OUT, "manifest.json")
    m = json.load(open(mpath, encoding="utf-8"))
    rows = [r for r in m["rows"] if not (r["role"] == "dallae" and r["cand"] not in "ABC")]
    state_path = os.path.join(OUT, "design_dallae.json")
    state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
    # 1) 라이브러리 아이 캐릭터
    for tag, vid in LIB:
        meta = CHILD[vid]
        for li, text in enumerate(LINES):
            f = "dallae_%s_%d.mp3" % (tag, li + 1)
            if tts(key, vid, text, os.path.join(OUT, f)):
                rows.append({"role": "dallae", "role_name": "달래", "cand": tag, "voice_id": vid, "voice_name": meta["name"].strip(),
                             "desc": (meta.get("description") or "").strip(), "age": meta.get("age"), "descriptive": meta.get("descriptive"),
                             "lang": meta.get("language"), "round": 2, "kind": "library", "line": li + 1, "text": text, "file": f})
    # 2) Voice Design
    for tag, label, desc in DESIGNS:
        st = state.get(tag, {})
        if not st.get("voice_id"):
            if not st.get("generated_voice_id"):
                s, d = call("POST", "/text-to-voice/design", key,
                            {"voice_description": desc, "model_id": "eleven_ttv_v3", "text": DESIGN_TEXT})
                if s != 200:
                    print("  ✗ design", tag, s, str(d)[:500])
                    continue
                pv = d["previews"]
                print("  design", tag, "미리듣기", len(pv))
                for i, p in enumerate(pv):
                    open(os.path.join(OUT, "dallae_%s_preview%d.mp3" % (tag, i + 1)), "wb").write(base64.b64decode(p["audio_base_64"]))
                st = {"label": label, "desc": desc, "previews": [p["generated_voice_id"] for p in pv], "generated_voice_id": pv[0]["generated_voice_id"]}
                state[tag] = st
                json.dump(state, open(state_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            s, d = call("POST", "/text-to-voice", key,
                        {"voice_name": "JH1477 dallae %s" % tag, "voice_description": desc, "generated_voice_id": st["generated_voice_id"]})
            if s != 200:
                print("  ✗ save", tag, s, str(d)[:500])
                continue
            st["voice_id"] = d["voice_id"]
            state[tag] = st
            json.dump(state, open(state_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("  저장", tag, d["voice_id"])
        for li, text in enumerate(LINES):
            f = "dallae_%s_%d.mp3" % (tag, li + 1)
            if tts(key, st["voice_id"], text, os.path.join(OUT, f)):
                rows.append({"role": "dallae", "role_name": "달래", "cand": tag, "voice_id": st["voice_id"],
                             "voice_name": "새로 지은 목소리 · " + st["label"], "desc": st["desc"], "age": "child", "descriptive": st["label"],
                             "lang": "ko", "round": 2, "kind": "design", "line": li + 1, "text": text, "file": f})
    d1 = sub(key)
    after = d1["character_limit"] - d1["character_count"]
    m["rows"] = rows
    m["round2"] = {"before": before, "after": after}
    json.dump(m, open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("잔여", before, "→", after, "(쓴 양", before - after, ") · 성우 칸", d1.get("voice_slots_used"), "/", d1.get("voice_limit"))


main()
