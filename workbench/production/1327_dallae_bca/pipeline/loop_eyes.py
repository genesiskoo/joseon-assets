"""loop_bca 를 「눈 뜬 채」 지시문으로 — 인자: <시드> <916.png> <태그 t11 …> [len]. 끝나면 이음·리타임."""
import glob, os, subprocess, sys

SCR = r"C:\ComfyUI\user\default\scripts"
PY = r"C:\ComfyUI\.venv\Scripts\python.exe"
seed, src, tag = int(sys.argv[1]), sys.argv[2], sys.argv[3]
LEN = sys.argv[4] if len(sys.argv) > 4 else "49"
if "ComfyUI" not in sys.executable:
    sys.exit(subprocess.run([PY, __file__] + sys.argv[1:], cwd=SCR, env=dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")).returncode)
sys.path.insert(0, SCR); os.chdir(SCR)
import loop_bca
loop_bca.SEED = seed
loop_bca.POS_S = ("calm relaxed standing still, gentle subtle breathing, shoulders and chest rise and fall slightly, "
    "bright wide open eyes looking straight at the viewer the whole time, one single quick blink and the eyes open fully again, "
    "the same cheerful closed-mouth smile throughout, alert lively expression, "
    "no arm movement, no hand gesture, no head turn, no head tilt, no body sway, no walking, no leaning, "
    "hair and clothes nearly still, fixed locked camera, consistent face and anatomy, plain background")
loop_bca.POS_C = ("calm relaxed standing still, gentle subtle breathing only, smooth continuous transition, "
    "no arm movement, no hand gesture, no head turn, no head tilt, no body sway, bright wide open eyes looking at the viewer, cheerful closed-mouth smile, "
    "hair and clothes settling softly, fixed locked camera, consistent face and anatomy, plain background")
loop_bca.NEG = "闭眼，眯眼，半闭眼，困倦，打瞌睡，眼神呆滞，squinting, half-closed eyes, eyes closed, sleepy, drowsy, " + loop_bca.NEG
sys.argv = ["loop_bca.py", "--backend", "cloud", "--src", src, "--tag", f"jo_gapdol_{tag}_", "--len", LEN, "--blen", LEN]
loop_bca.main()
r = subprocess.run([PY, "joseon_portrait_post.py", "--chars", f"gapdol_{tag}", "--skip-sheet"], cwd=SCR, capture_output=True)
print(tag, [ln.strip() for ln in r.stdout.decode("utf-8", "replace").splitlines() if "stitch:" in ln or "loop:" in ln], flush=True)
print("DONE", tag, glob.glob(rf"C:\ComfyUI\review\staff_idle_test\jo_gapdol_{tag}_BCA_loop_M*_RETIME_s06_80c.webp"), flush=True)
