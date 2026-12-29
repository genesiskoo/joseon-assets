"""못골에서 촬영한 프레임을 원속도로 묶고, 한 주기의 두 시점을 나란히 놓는다."""

import json
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parents[1]
out = here / "vis"
out.mkdir(exist_ok=True)
actors = json.loads((here / "frames/times.json").read_text(encoding="utf8"))
crop = "crop=480:540:0:0"


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


for actor, rec in actors.items():
    folder = here / "frames" / actor
    times = rec["times"]
    assert all(abs(t - i / 30) < 0.001 for i, t in enumerate(times))
    if len(times) > 240:
        ffmpeg(
            "-i",
            folder / "0181.jpg",
            "-i",
            folder / "0240.jpg",
            "-filter_complex",
            f"[0:v]{crop}[l];[1:v]{crop}[r];[l][r]hstack=inputs=2",
            "-frames:v",
            "1",
            "-q:v",
            "1",
            out / (actor + ".jpg"),
        )
    ffmpeg(
        "-framerate",
        "30",
        "-i",
        folder / "%04d.jpg",
        "-frames:v",
        str(len(times)),
        "-vf",
        crop,
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "14",
        "-g",
        "30",
        "-movflags",
        "+faststart",
        out / (actor + ".mp4"),
    )
