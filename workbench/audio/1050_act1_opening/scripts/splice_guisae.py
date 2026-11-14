import wave, numpy as np
D = "C:/Users/FORYOUCOM/ego/suno-1050/"
O = "C:/workspace/joseon-assets/workbench/audio/1050_act1_opening/suno_fix/"
def load(p):
    w = wave.open(p); sr = w.getframerate()
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768, sr
FIX, sr = load(O + "B1_fixed.wav")
SHIFT = 5.550           # B1 time = fixed time + SHIFT between join1 and join2
CUT_B1 = 147.70         # quiet after the small drum hit (B1 147.45 ~ clip 1.45, clip starts at B1 146.000)
CUT_FIX = CUT_B1 - SHIFT
CUT_CLIP = CUT_B1 - 146.0
XF = int(0.06 * sr)
t = np.linspace(0, np.pi / 2, XF)[:, None]
for v in ("guisaeF_v1", "guisaeF_v2"):
    G, _ = load(D + v + ".wav")
    a = FIX[: int(CUT_FIX * sr) + XF // 2]
    b = G[int(CUT_CLIP * sr) - XF // 2:]
    out = np.concatenate([a[:-XF], a[-XF:] * np.cos(t) + b[:XF] * np.sin(t), b[XF:]])
    lv = 20 * np.log10(np.sqrt(np.mean(G[int(2 * sr):] ** 2)) + 1e-9)
    w = wave.open(O + f"B1_{v}.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    print(v, f"out {len(out) / sr:.2f}s join {CUT_FIX:.2f}s clip level {lv:.1f} dB peak {np.abs(out).max():.2f}")
