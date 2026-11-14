import wave, numpy as np
D = "C:/Users/FORYOUCOM/ego/suno-1050/"
OUT = "C:/workspace/joseon-assets/workbench/audio/1050_act1_opening/suno_fix/B1_fixed.wav"
def load(n):
    w = wave.open(D + n + ".wav"); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768
    return x, sr
B, sr = load("B1_full"); A, _ = load("fixA_v1"); F, _ = load("fixB_v1")
def onset(x, a, b, jump=12):
    m = x[int(a * sr):int(b * sr)].mean(1); hop = int(0.005 * sr)
    db = np.array([20 * np.log10(np.sqrt(np.mean(m[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(m) - hop, hop)])
    base = np.median(db[:20])
    i = int(np.argmax(db > base + jump))
    return a + i * 0.005
# matching events
oA = onset(A, 41.2, 41.8); oB1a = onset(B, 46.7, 47.3)
oF = onset(F, 1.2, 1.7); oB1b = onset(B, 157.2, 157.7)
print(f"A onset {oA:.3f} ~ B1 {oB1a:.3f} (off {oB1a - oA:.3f}) | F hit {oF:.3f} ~ B1 {oB1b:.3f} (off {oB1b - oF:.3f})")
XF = int(0.06 * sr)
def xfade(x, y):
    t = np.linspace(0, np.pi / 2, XF)[:, None]
    return np.concatenate([x[:-XF], x[-XF:] * np.cos(t) + y[:XF] * np.sin(t), y[XF:]])
# cut 1: 120 ms before the vocal onset, inside the quiet bed
c1A = oA - 0.12; c1B = oB1a - 0.12
# cut 2: 500 ms after the drum hit, in the pause before the next line
c2B = oB1b + 0.5; c2F = oF + 0.5
p1 = A[: int(c1A * sr) + XF // 2]
p2 = B[int(c1B * sr) - XF // 2: int(c2B * sr) + XF // 2]
p3 = F[int(c2F * sr) - XF // 2:]
out = xfade(xfade(p1, p2), p3)
def lvl(x, a, b): return 20 * np.log10(np.sqrt(np.mean(x[int(a * sr):int(b * sr)] ** 2)) + 1e-9)
print(f"levels: A 0-41 {lvl(A,0,41):.1f}  B1 47-157 {lvl(B,47,157):.1f}  F 2-21 {lvl(F,2,21):.1f}  B1 158-177 {lvl(B,158,177):.1f}")
pk = np.abs(out).max(); print("peak", pk)
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
j1 = c1A; j2 = c1A + (c2B - c1B)
print(f"out {len(out) / sr:.2f}s · 이음1 {j1:.2f}s · 이음2 {j2:.2f}s · B1 원곡 시각 = 출력 + {c1B - c1A:.3f} (이음1~2 사이)")
