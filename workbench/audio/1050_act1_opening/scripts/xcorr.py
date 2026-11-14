import wave, numpy as np, sys
D = "C:/Users/FORYOUCOM/ego/suno-1050/"
def load(n):
    w = wave.open(D + n + ".wav"); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2).mean(1) / 32768
    return x, sr
B, sr = load("B1_full")
def best(seg, lo, hi):
    # normalized xcorr of seg against B[lo:hi]
    ref = B[lo:hi]
    n = len(ref) + len(seg)
    N = 1 << (n - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(ref, N) * np.conj(np.fft.rfft(seg, N)), N)[: len(ref) - len(seg) + 1]
    cs = np.concatenate([[0.0], np.cumsum(ref.astype(np.float64) ** 2)])
    e = np.sqrt(np.maximum(cs[len(seg):] - cs[:-len(seg)], 0)) * np.sqrt((seg ** 2).sum()) + 1e-9
    r = c / e
    i = int(np.argmax(r))
    return (lo + i) / sr, float(r[i])
for name, lo_s, hi_s in [("fixA_v1", 0, 80), ("fixB_v1", 130, 177.6)]:
    X, _ = load(name)
    print("==", name, len(X) / sr)
    blk = int(0.5 * sr)
    for t in np.arange(0, len(X) / sr - 0.5, 0.5):
        seg = X[int(t * sr): int(t * sr) + blk]
        if (seg ** 2).mean() < 1e-6:
            print(f"  {t:5.1f} silent"); continue
        pos, r = best(seg, int(lo_s * sr), int(hi_s * sr))
        print(f"  {t:5.1f} -> B1 {pos:7.3f}  off {pos - t:+8.3f}  r={r:.3f}")
