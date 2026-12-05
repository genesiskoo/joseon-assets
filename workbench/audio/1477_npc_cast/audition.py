"""#1477 오디션 — 역할 3 × 후보 3 × 대사 2 = 18클립 (eleven_v4 · ko · 안정 0.5 · 닮음 0.75 = 본 녹음과 같은 설정).
이미 있는 파일은 건너뛴다. 키는 출력하지 않는다."""
import json, os, sys, urllib.request, urllib.error
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = r"C:\workspace\joseon-assets\workbench\audio\1477_npc_cast\audition"
API = "https://api.elevenlabs.io/v1"
SHARED = {v["voice_id"]: v for v in json.load(open(os.path.join(HERE, "shared_ko.json"), encoding="utf-8"))}
ROLES = {
    "dallae": {
        "name": "달래",
        "voices": ["O2KReOFLpoR65nz6C9Se", "vJ170fCwESgE1tjW39So", "Lb7qkOn5hF8p7qfCDH8q"],
        "lines": ["도사예요? 진짜 도사? 아부지 기다려요. 갈 베러 나루에 갔는데 안 와요.",
                  "아부지는요? 같이 안 왔어요? …그럼 이제 안 와요?"],
    },
    "gapdol": {
        "name": "갑돌",
        "voices": ["HrAPO433QYkPmU4F4CHw", "1W00IGEmNmwmsDeYy7ag", "nrHAD53jYEGsNyVoQiv6"],
        "lines": ["도사 양반이오? 주모가 그러던데, 도사 양반 국은 곱빼기로 퍼 준다고.",
                  "도사 양반! 주모가 범한테 잡혀갔소! 산에서 주모 목소리가 났다오. 살려 달라고!"],
    },
    "gaksi": {
        "name": "우렁각시",
        "voices": ["KqpuJjfj0v99fo4RUJwg", "JpGoUJuLFthrFkcdBy4k", "raTcx22daiyhuIriH0Vf"],
        "lines": ["곧 오세요. 오늘은 늦으시네. 식기 전에 오셔야 할 텐데.",
                  "…그러셨군요. 상 치우겠습니다. 오래 기다렸네요, 그분도, 저도."],
    },
}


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
        with urllib.request.urlopen(req, timeout=180) as r:
            b = r.read()
            return (r.status, b if raw else json.loads(b or b"{}"))
    except urllib.error.HTTPError as e:
        return (e.code, e.read().decode("utf-8", "replace")[:400])


def remaining(key):
    s, d = call("GET", "/user/subscription", key)
    return d["character_limit"] - d["character_count"]


def main():
    key = load_key()
    os.makedirs(OUT, exist_ok=True)
    before = remaining(key)
    s, mine = call("GET", "/voices", key)
    have = {v["voice_id"] for v in mine.get("voices", [])}
    print("내 성우", len(have), "· 잔여", before)
    manifest = []
    for role, r in ROLES.items():
        for vi, vid in enumerate(r["voices"]):
            meta = SHARED[vid]
            tag = "ABC"[vi]
            for li, text in enumerate(r["lines"]):
                path = os.path.join(OUT, "%s_%s_%d.mp3" % (role, tag, li + 1))
                row = {"role": role, "role_name": r["name"], "cand": tag, "voice_id": vid, "voice_name": meta["name"].strip(),
                       "desc": (meta.get("description") or "").strip(), "age": meta.get("age"), "descriptive": meta.get("descriptive"),
                       "line": li + 1, "text": text, "file": os.path.basename(path)}
                if not os.path.exists(path):
                    body = {"text": text, "model_id": "eleven_v4", "language_code": "ko",
                            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
                    s, b = call("POST", "/text-to-speech/%s?output_format=mp3_44100_128" % vid, key, body, raw=True)
                    if s != 200 and vid not in have:
                        print("  직접 호출 실패", s, str(b)[:200], "→ 내 성우에 더한 뒤 다시")
                        s2, b2 = call("POST", "/voices/add/%s/%s" % (meta["public_owner_id"], vid), key,
                                      {"new_name": "JH1477 %s %s" % (role, meta["name"].strip()[:40])})
                        print("  더하기", s2, str(b2)[:200])
                        if s2 == 200:
                            have.add(vid)
                            row["added_as"] = b2.get("voice_id")
                            vid_use = b2.get("voice_id") or vid
                            s, b = call("POST", "/text-to-speech/%s?output_format=mp3_44100_128" % vid_use, key, body, raw=True)
                            row["voice_id"] = vid_use
                    if s != 200:
                        print("  ✗", role, tag, li + 1, s, str(b)[:300])
                        row["error"] = "%s %s" % (s, str(b)[:200])
                    else:
                        open(path, "wb").write(b)
                        print("  ✓", os.path.basename(path), len(b))
                manifest.append(row)
    after = remaining(key)
    json.dump({"before": before, "after": after, "rows": manifest}, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("잔여", before, "→", after, "(쓴 양", before - after, ")")


main()
