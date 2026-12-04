"""#1327~#1329 대화 초상 선명도 + 시트 — #1257 길을 달래·갑돌·억쇠에 (도깨비 #1326 batch.py에서 옮김).
리타임 루프(480×864, 80f) → SeedVR2 7B 2배(Comfy Cloud) → 색 원본 + 결만 SeedVR2 → 시트 셀 600×1080(birefnet-general + 위 정사각 96, #1433).
단계마다 결과가 있으면 건너뛴다. 먼저 돌릴 것:
  loop_bca.py --backend cloud --src <id>_916.png --tag jo_<id>_t1_ --len 81 --blen 81
  joseon_portrait_post.py --chars <id>_t1 --skip-sheet
사용(ComfyUI venv 파이썬으로): python svr_batch.py <작업 폴더> <시트 출력 폴더> [dallae_t1,gapdol_t1,eoksoe_t1]
"""
import glob, json, subprocess, sys, time
from pathlib import Path
from PIL import Image, ImageSequence

sys.path.insert(0, r"C:\ComfyUI\user\default\scripts")
from wai_cloud_lib import CloudAPI, CLOUD_API  # noqa: E402

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from dtlib import detail_transfer  # noqa: E402

REVIEW = Path(r"C:\ComfyUI\review\staff_idle_test")
SCRIPTS = Path(r"C:\ComfyUI\user\default\scripts")
VENV_PY = r"C:\ComfyUI\.venv\Scripts\python.exe"
ALL = ("dallae_t1", "gapdol_t1", "eoksoe_t1")
TAG = "jo1327"
PAD = 8


def source(ch):
    hits = sorted(glob.glob(str(REVIEW / f"jo_{ch}_BCA_loop_M*_cframp_RETIME_s06_80c.webp")))
    if not hits:
        raise SystemExit(f"{ch}: 리타임 루프 없음 — loop_bca + joseon_portrait_post --skip-sheet 먼저")
    return Path(hits[-1])


def graph(video_name: str, prefix: str) -> dict:
    return {
        "1": {"class_type": "VHS_LoadVideo", "inputs": {"video": video_name, "force_rate": 0, "custom_width": 0, "custom_height": 0,
                                                        "frame_load_cap": 0, "skip_first_frames": 0, "select_every_nth": 1, "format": "None"}},
        "2": {"class_type": "SeedVR2LoadDiTModel", "inputs": {"model": "seedvr2_ema_7b_fp8_e4m3fn_mixed_block35_fp16.safetensors", "device": "cuda:0"}},
        "3": {"class_type": "SeedVR2LoadVAEModel", "inputs": {"model": "ema_vae_fp16.safetensors", "device": "cuda:0",
                                                              "encode_tiled": True, "encode_tile_size": 1024, "encode_tile_overlap": 128,
                                                              "decode_tiled": True, "decode_tile_size": 1024, "decode_tile_overlap": 128}},
        "4": {"class_type": "SeedVR2VideoUpscaler", "inputs": {"image": ["1", 0], "dit": ["2", 0], "vae": ["3", 0], "seed": 42, "resolution": 960,
                                                               "max_resolution": 0, "batch_size": 97, "uniform_batch_size": False,
                                                               "color_correction": "lab", "offload_device": "cpu"}},
        "5": {"class_type": "SaveImage", "inputs": {"images": ["4", 0], "filename_prefix": prefix}},
    }


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], cwd=str(SCRIPTS), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print((r.stdout or "")[-1500:], (r.stderr or "")[-1500:]); raise SystemExit(f"실패: {cmd[1]}")
    return r.stdout


def main():
    work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    ids = sys.argv[3].split(",") if len(sys.argv) > 3 else list(ALL)
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    c = CloudAPI()
    jobs_p = work / "jobs.json"
    jobs = json.loads(jobs_p.read_text()) if jobs_p.exists() else {}
    # ① 앞뒤 8프레임씩 이어 97프레임 무손실 mp4 → 업로드 → 제출
    for ch in ids:
        d = work / ch; d.mkdir(exist_ok=True)
        if ch in jobs: continue
        fr = [f.convert("RGB").copy() for f in ImageSequence.Iterator(Image.open(source(ch)))]
        assert len(fr) == 80 and fr[0].size == (480, 864), (ch, len(fr), fr[0].size)
        seq = fr[-PAD:] + fr + fr[:PAD + 1]
        (d / "in").mkdir(exist_ok=True)
        for i, f in enumerate(seq): f.save(d / "in" / f"f{i:03d}.png")
        mp4 = d / "pad97.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "16", "-i", str(d / "in" / "f%03d.png"),
                        "-c:v", "libx264", "-crf", "0", "-preset", "veryslow", "-pix_fmt", "yuv444p", str(mp4)], check=True)
        with open(mp4, "rb") as f:
            r = c.s.post(f"{CLOUD_API}/api/upload/image", files={"image": (f"{TAG}_{ch}.mp4", f, "video/mp4")},
                         data={"type": "input", "overwrite": "true"}, timeout=600)
        if r.status_code != 200: raise SystemExit(f"{ch} 업로드 HTTP {r.status_code}: {r.text[:300]}")
        j = r.json(); name = (j.get("subfolder") + "/" if j.get("subfolder") else "") + j["name"]
        pid = c.submit(graph(name, f"{TAG}_{ch}"))
        jobs[ch] = pid; jobs_p.write_text(json.dumps(jobs, indent=1)); print(f"{ch} 제출 {pid}", flush=True)
    # ② 끝나는 대로 내려받기 → 합성 → 시트
    for ch in ids:
        d = work / ch; up = d / "up"; pid = jobs[ch]
        if not (up / "raw_096.png").exists():
            if not c.wait(pid, timeout=3600, label=ch + " "): raise SystemExit(f"{ch} 클라우드 실패 {c.status_full(pid)}")
            outs = c.outputs(pid, exts=(".png",))
            assert len(outs) == 97, (ch, len(outs))
            up.mkdir(exist_ok=True)
            for i, (fn, sub, ft) in enumerate(outs): c.download(fn, sub, ft, up / f"raw_{i:03d}.png")
            print(f"{ch} 내려받음", flush=True)
        loop = REVIEW / f"{TAG}_{ch}_SVR2dt_80c.webp"
        if not loop.exists():
            fr = [detail_transfer(Image.open(d / "in" / f"f{i:03d}.png").convert("RGB"), Image.open(up / f"raw_{i:03d}.png").convert("RGB"))
                  for i in range(PAD, PAD + 80)]
            fr[0].save(loop, save_all=True, append_images=fr[1:], duration=62, loop=0, lossless=True, method=4)
        sheet = out / f"{ch}_idle_sheet.webp"
        if (out / f"{ch}.done").exists(): continue
        t0 = time.time()
        run([VENV_PY, "rembg_pingpong_sheet.py", loop, f"{ch}_idle", "--no-pingpong", "--target-frames", 80, "--scale", 0.625,
             "--fps", 8, "--out-dir", out, "--model", "birefnet-general", "--top-square", 96])
        meta = out / f"{ch}_idle_meta.json"; stab = d / "stab.png"
        run([VENV_PY, "alpha_stabilize.py", sheet, "--meta", meta, "--out", stab, "--win", 5, "--lum-smooth", 5])
        run([VENV_PY, "alpha_clean_sheet.py", stab, "--meta", meta, "--out", sheet])
        chroma = out / f"{ch}_idle_chroma00FF00.webp"
        if chroma.exists(): chroma.replace(d / chroma.name)
        f0 = out / f"{ch}_idle_frame0_alpha.png"   # 배율 기준 = 480×864 (README #1257)
        Image.open(f0).convert("RGBA").resize((480, 864), Image.LANCZOS).save(f0)
        m = json.loads(meta.read_text(encoding="utf-8"))
        m["source"] = loop.name
        meta.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        (out / f"{ch}.done").write_text("ok")
        print(f"{ch} 시트 {m['fw']}x{m['fh']} rest={m.get('rest')} ({time.time()-t0:.0f}초)", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
