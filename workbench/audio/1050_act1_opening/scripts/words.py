import wave, numpy as np, subprocess
from faster_whisper import WhisperModel
D = "C:/Users/FORYOUCOM/ego/suno-1050/"
m = WhisperModel("medium", device="cpu", compute_type="int8")
jobs = [("fixA_v1", 36, 43.84), ("B1_full", 42, 52), ("fixB_v1", 0, 5), ("B1_full", 153, 161)]
def load(n):
    w = wave.open(D + n + ".wav"); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2).mean(1) / 32768
    return x, sr
for n, a, b in jobs:
    x, sr = load(n)
    seg = x[int(a * sr): int(b * sr)]
    tmp = D + "_cut.wav"
    y = (seg[::3] * 32767).astype(np.int16)  # 16k
    w = wave.open(tmp, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(y.tobytes()); w.close()
    segs, _ = m.transcribe(tmp, language="ko", word_timestamps=True, condition_on_previous_text=False, vad_filter=False)
    print("==", n, a, b)
    for s in segs:
        print("   ", " ".join(f"{wd.word.strip()}[{a + wd.start:.2f}-{a + wd.end:.2f}]" for wd in s.words))
    # 50 ms rms profile, mark quiet dips
    hop = int(0.05 * sr)
    r = np.array([np.sqrt(np.mean(seg[i:i + hop] ** 2)) for i in range(0, len(seg) - hop, hop)])
    db = 20 * np.log10(r + 1e-9)
    print("    rms50ms:", " ".join(f"{a + i * 0.05:.2f}:{v:.0f}" for i, v in enumerate(db) if i % 2 == 0))
