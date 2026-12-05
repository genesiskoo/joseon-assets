"""ElevenLabs 공유 라이브러리 한국어 성우 목록 (조회만 · 무료). 키는 출력하지 않는다."""
import json, os, sys, urllib.request, urllib.parse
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


def main():
    key = load_key()
    out = {}
    for gender in ("female", "male"):
        page = 0
        while True:
            q = urllib.parse.urlencode({"language": "ko", "gender": gender, "page_size": 100, "page": page})
            d = get("/shared-voices?" + q, key)
            for v in d.get("voices", []):
                out[v["voice_id"]] = v
            if not d.get("has_more"):
                break
            page += 1
            if page > 12:
                break
    json.dump(list(out.values()), open(os.path.join(HERE, "shared_ko.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("total", len(out))
    from collections import Counter
    print(Counter((v.get("gender"), v.get("age")) for v in out.values()))


main()
