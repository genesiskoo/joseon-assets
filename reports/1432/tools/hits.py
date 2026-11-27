"""장면의 게임 소리에서 「탁」(타격 · 터짐) 순간을 프레임 단위로 찾는다 — 흔들림을 진짜 타격에 맞추려고.
hits(avi, begin_frame, n_frames) → 장면 안 프레임 번호 줄. 결과는 scratchpad/hits_cache.json에 적어 둔다."""
import json, os, subprocess
import numpy as np
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hits_cache.json")
_c = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def hits(avi, begin, n, gap=7, ratio=1.7):
    key = f"{avi}|{begin}|{n}|{gap}|{ratio}"
    if key in _c:
        return _c[key]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{begin / 60:.4f}", "-t", f"{n / 60:.4f}", "-i", avi, "-vn", "-ac", "1", "-ar", "48000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    k = len(a) // 800
    e = np.sqrt((a[:k * 800].reshape(k, 800) ** 2).mean(axis=1) + 1e-9)
    out, last = [], -99
    for i in range(2, k):
        base = np.median(e[max(0, i - 14):i])
        if e[i] > ratio * base and e[i] > 0.02 and e[i] >= e[i - 1] and i - last >= gap:
            out.append(int(i))
            last = i
    _c[key] = out
    json.dump(_c, open(CACHE, "w"))
    return out
