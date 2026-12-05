import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(HERE, "shared_ko.json"), encoding="utf-8"))
print("keys:", sorted(V[0].keys()))


def text(v):
    return " ".join(str(v.get(k, "")) for k in ("name", "description", "descriptive", "use_case", "accent")).lower()


def native(v):
    return v.get("language") == "ko"


def show(title, rows, n=18):
    print("\n==", title, len(rows))
    rows = sorted(rows, key=lambda v: -(v.get("usage_character_count_1y") or 0))[:n]
    for v in rows:
        print("%s | %s | %s/%s | %s | %s | use1y=%s clone=%s | %s" % (
            v["voice_id"], v.get("name", "")[:34], v.get("gender"), v.get("age"), v.get("descriptive"), v.get("use_case"),
            v.get("usage_character_count_1y"), v.get("cloned_by_count"), (v.get("description") or "").replace("\n", " ")[:150]))


kid = re.compile(r"child|kid|girl|little|어린|아이|소녀|꼬마|여자아이|초등|cute|귀여|young girl|teen")
show("달래 후보 (여 · 아이 결)", [v for v in V if native(v) and v.get("gender") == "female" and kid.search(text(v))], 30)
boy = re.compile(r"energetic|bright|cheerful|lively|excited|밝|활기|들뜬|명랑|youth|청년|총각|boyish|playful|friendly")
show("갑돌 후보 (남 · 젊음 · 들뜸)", [v for v in V if native(v) and v.get("gender") == "male" and v.get("age") == "young" and boy.search(text(v))], 30)
soft = re.compile(r"soft|gentle|calm|warm|whisper|차분|부드|다정|조용|고운|단아|serene|tender|soothing")
show("우렁각시 후보 (여 · 젊음 · 차분)", [v for v in V if native(v) and v.get("gender") == "female" and v.get("age") == "young" and soft.search(text(v))], 30)
