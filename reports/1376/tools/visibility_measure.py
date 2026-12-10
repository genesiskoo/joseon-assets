#!/usr/bin/env python3
"""전/후 영상이 휴대폰 크기·압축 뒤에도 달라 보이는지 잰다 (개발일지 stage 1, 대본 전).

PC 재구성판(2026-12-11 Claude): 박스의 시안별 visibility_measure.py가 PC로 안 와서, 12/8 기록에 적힌 조건
(휴대폰 크기 0.36 · 6Mbps · 30px 칸 · 밝기 차 + ΔE)대로 다시 쓴 것. 박스판과 숫자가 같다는 보장은 없다 —
그래서 값을 아는 옛 영상(#906 가까이 54.7 · #1367 SIDE 6.16)을 같이 재서 눈금을 맞춰 본다.

쓰는 법:
  visibility_measure.py --before B.mp4 --after A.mp4 [--t0 S --t1 S] [--block 30] [--json out.json]
  visibility_measure.py --sbs LEFT_RIGHT.mp4 ...        (왼쪽 절반 = 전, 오른쪽 절반 = 후)
값: 프레임마다 「가장 다른 칸」의 평균 밝기 차(0~255)와 ΔE(CIE76) → 프레임들에 걸친 중앙값·최소·최대.
    곁들여 화면 전체 평균 차, 차이가 기준(밝기 차 10)을 넘는 칸의 비율.
기준선(12/8 기록): ≈5.5~7 아래면 휴대폰에서 안 보인다고 본다.
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
import cv2

PHONE_W = 390          # 1080 x 0.36 ≈ 389 → 짝수(x264 yuv420p)
BITRATE = "6M"


def phone_copy(src, crop, t0, t1, out):
    vf = (crop + "," if crop else "") + f"scale={PHONE_W}:-2,fps=10"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if t0 is not None: cmd += ["-ss", str(t0)]
    if t1 is not None: cmd += ["-to", str(t1)]
    cmd += ["-i", src, "-an", "-vf", vf, "-c:v", "libx264", "-b:v", BITRATE, "-maxrate", BITRATE, "-bufsize", "12M",
            "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True)


def frames(path):
    cap = cv2.VideoCapture(path)
    out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f)
    cap.release()
    return out


def block_means(a, block):
    h, w = a.shape[:2]
    hh, ww = h // block * block, w // block * block
    a = a[:hh, :ww]
    return a.reshape(hh // block, block, ww // block, block).mean(axis=(1, 3))


def measure(fb, fa, block):
    n = min(len(fb), len(fa))
    top_l, top_e, mean_l, share = [], [], [], []
    for i in range(n):
        b, a = fb[i], fa[i]
        if b.shape != a.shape:
            a = cv2.resize(a, (b.shape[1], b.shape[0]))
        gl = np.abs(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32) - cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32))
        lb = cv2.cvtColor(b.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)
        la = cv2.cvtColor(a.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)
        de = np.sqrt(((lb - la) ** 2).sum(axis=2))
        bl, be = block_means(gl, block), block_means(de, block)
        top_l.append(float(bl.max())); top_e.append(float(be.max()))
        mean_l.append(float(gl.mean())); share.append(float((bl > 10.0).mean()))
    med = lambda x: round(float(np.median(x)), 2)
    return {"frames": n, "block": block,
            "top_block_luma": {"median": med(top_l), "min": round(min(top_l), 2), "max": round(max(top_l), 2)},
            "top_block_dE": {"median": med(top_e), "min": round(min(top_e), 2), "max": round(max(top_e), 2)},
            "mean_luma_diff": med(mean_l), "blocks_over_10_share": med(share)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before"); ap.add_argument("--after"); ap.add_argument("--sbs")
    ap.add_argument("--t0", type=float); ap.add_argument("--t1", type=float)
    ap.add_argument("--block", type=int, default=30); ap.add_argument("--json")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        pb, pa = os.path.join(td, "b.mp4"), os.path.join(td, "a.mp4")
        if a.sbs:
            phone_copy(a.sbs, "crop=iw/2:ih:0:0", a.t0, a.t1, pb)
            phone_copy(a.sbs, "crop=iw/2:ih:iw/2:0", a.t0, a.t1, pa)
        elif a.before and a.after:
            phone_copy(a.before, "", a.t0, a.t1, pb)
            phone_copy(a.after, "", a.t0, a.t1, pa)
        else:
            sys.exit("--before/--after 또는 --sbs 가 필요하다")
        r = measure(frames(pb), frames(pa), a.block)
    r["source"] = a.sbs or [a.before, a.after]
    tl, te = r["top_block_luma"], r["top_block_dE"]
    print("VIS frames=%d block=%d | 밝기 차 중앙 %.2f (최소 %.2f · 최대 %.2f) | dE 중앙 %.2f (최소 %.2f · 최대 %.2f) | 전체 평균 %.2f · 차 10 넘는 칸 %.0f%%"
          % (r["frames"], r["block"], tl["median"], tl["min"], tl["max"], te["median"], te["min"], te["max"],
             r["mean_luma_diff"], r["blocks_over_10_share"] * 100))
    if a.json:
        json.dump(r, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
