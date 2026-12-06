# 받아쓰기 버릇 시험: 같은 음성에 (A) 원 설정 그대로 (B) 사투리 말끝 예시를 앞글로 준 설정 — 말끝이 앞글만으로 뒤집히면 받아쓰기는 말끝 판정 근거가 못 된다
import json, sys, time
from faster_whisper import WhisperModel
D = sys.argv[1]
M = {m["key"]: m for m in json.load(open(D + "/measure.json", encoding="utf-8"))}
I = {m["key"]: m["script"] for m in json.load(open(D + "/measure_items.json", encoding="utf-8"))}
keys = [l.strip() for l in open(sys.argv[2], encoding="utf-8") if l.strip()]
model = WhisperModel("medium", device="cpu", compute_type="int8", local_files_only=True)
PROMPT = "주막 주모는 말끝을 이렇게 맺는다. 어서 오시우. 잘 왔수. 그건 내가 했수. 많이 드시우."
out = []
t0 = time.time()
for k in keys:
    path = D + "/wav/" + k + ".wav"
    row = {"key": k, "script": I[k], "json": M[k]["heard"]}
    for name, kw in (("A", {}), ("B", {"initial_prompt": PROMPT})):
        segs, _ = model.transcribe(path, language="ko", beam_size=5, condition_on_previous_text=False, word_timestamps=True, **kw)
        segs = list(segs)
        row[name] = " ".join(s.text.strip() for s in segs)
        words = [w for s in segs for w in (s.words or [])]
        row[name + "_last"] = [(w.word.strip(), round(w.probability, 2)) for w in words[-2:]]
        row[name + "_lp"] = round(sum(s.avg_logprob for s in segs) / max(1, len(segs)), 2)
    out.append(row)
    print(k, "|", row["script"], "\n   json:", row["json"], "\n   A   :", row["A"], row["A_last"], row["A_lp"], "\n   B   :", row["B"], row["B_last"], row["B_lp"], flush=True)
json.dump(out, open("stt_out.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sec", round(time.time() - t0))
