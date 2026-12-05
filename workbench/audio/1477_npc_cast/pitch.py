"""오디션 클립 음높이(F0 중앙값) · 길이 · 말 빠르기 — 귀 대신 재는 참고값."""
import json, os, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
OUT = r"C:\workspace\joseon-assets\workbench\audio\1477_npc_cast\audition"
SR = 16000


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def f0s(x):
    win, hop = int(SR * 0.04), int(SR * 0.01)
    lo, hi = int(SR / 500), int(SR / 70)
    out = []
    peak = np.max(np.abs(x)) + 1e-9
    for i in range(0, len(x) - win, hop):
        w = x[i:i + win]
        if np.sqrt(np.mean(w * w)) < 0.04 * peak * 3:
            continue
        w = w - np.mean(w)
        ac = np.correlate(w, w, "full")[win - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45:
            out.append(SR / k)
    return np.array(out)


m = json.load(open(os.path.join(OUT, "manifest.json"), encoding="utf-8"))
agg = {}
for r in m["rows"]:
    x = decode(os.path.join(OUT, r["file"]))
    f = f0s(x)
    dur = len(x) / SR
    r["f0"] = float(np.median(f)) if len(f) else 0.0
    r["f0_p10"] = float(np.percentile(f, 10)) if len(f) else 0.0
    r["f0_p90"] = float(np.percentile(f, 90)) if len(f) else 0.0
    r["dur"] = dur
    r["cps"] = len(r["text"].replace(" ", "")) / dur
    agg.setdefault((r["role"], r["cand"], r["voice_name"]), []).append(r)
for (role, cand, name), rows in agg.items():
    print("%-7s %s %-40s F0 %3.0f Hz (%3.0f~%3.0f) · %.1f자/초 · %.1f초" % (
        role, cand, name[:40], np.mean([r["f0"] for r in rows]), np.mean([r["f0_p10"] for r in rows]),
        np.mean([r["f0_p90"] for r in rows]), np.mean([r["cps"] for r in rows]), sum(r["dur"] for r in rows)))
json.dump(m, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
