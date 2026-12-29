"""못골 대기 한 주기를 같은 시점끼리 비교한다. proof.py all 또는 proof.py Resident1 gapdol"""

import argparse
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "vis"
FONTS = Path(os.environ["WINDIR"]) / "Fonts"
NAMES = {
    "Resident1": "분이네",
    "Resident2": "뒷집 할멈",
    "Resident3": "돌쇠 아범",
    "Resident4": "순덕이네",
    "Resident5": "억대",
    "Resident6": "막내 총각",
    "gapdol": "갑돌",
    "dallae": "달래",
    "eoksoe": "억쇠",
}
FPS, COUNT = 30, 460


def frames(version, actor):
    path = ROOT / version / "frames" / actor
    if (
        version == "before"
        and not path.is_dir()
        and actor in ("Resident1", "Resident3", "gapdol")
    ):
        path = ROOT.parent / "frames" / actor
    for i in range(COUNT):
        if not (path / f"{i:04d}.jpg").is_file():
            raise FileNotFoundError(path / f"{i:04d}.jpg")
    return ["-framerate", str(FPS), "-start_number", "0", "-i", path / "%04d.jpg"]


def header(actor):
    def title(text, center, size, color, font="malgunbd.ttf"):
        return (
            f"drawtext=fontfile={font}:text='{text}':fontsize={size}:fontcolor=0x{color}:"
            f"x={center}-text_w/2:y=(58-text_h)/2"
        )

    return ",".join(
        [
            "pad=960:600:0:60:color=0x141b20",
            "drawbox=x=0:y=57:w=480:h=3:c=0xbb9670:t=fill",
            "drawbox=x=480:y=57:w=480:h=3:c=0x68c5b6:t=fill",
            title(
                f"{list(NAMES).index(actor) + 1:02} / 09",
                58,
                18,
                "b6b9b9",
                "consola.ttf",
            ),
            title("수정 전", 240, 22, "e5c29b"),
            title(NAMES[actor], 480, 26, "fbf4e5"),
            title("수정 후", 720, 22, "8de0cd"),
            title(
                r"%{eif\:floor(t)\:d\:2}.%{eif\:round((t-floor(t))*100)\:d\:2} s",
                896,
                18,
                "c3cbcb",
                "consola.ttf",
            ),
        ]
    )


def encode(actor, inputs, graph, rate, still=False):
    video = OUT / f"{actor}.mp4"
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-filter_complex_threads",
        "4",
        *inputs,
        "-filter_complex",
        graph,
        "-map",
        "[movie]",
        "-an",
        "-frames:v",
        str(COUNT),
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-preset",
        "fast",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "16",
        "-maxrate",
        f"{rate}k",
        "-bufsize",
        f"{rate}k",
        "-g",
        str(FPS),
        "-movflags",
        "+faststart",
        video,
    ]
    if still:
        args += ["-map", "[still]", "-frames:v", "1", "-q:v", "1", OUT / f"{actor}.jpg"]
    subprocess.run(args, cwd=FONTS, check=True)
    count = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            video,
        ]
    )
    size = video.stat().st_size
    if int(count) != COUNT or size >= 9_800_000:
        raise ValueError((actor, count, size))
    print(f"{actor}  {COUNT}장  {size / 1e6:.2f} MB", flush=True)


def pair(actor):
    inputs = frames("before", actor) + frames("after", actor)
    graph = (
        "[0:v]crop=480:540:0:0[l];[1:v]crop=480:540:0:0[r];"
        f"[l][r]hstack,{header(actor)},split[movie][photo];"
        r"[photo]select=eq(n\,181)[still]"
    )
    encode(actor, inputs, graph, 1300, still=True)


def grid():
    inputs, tiles = [], []
    for i, actor in enumerate(NAMES):
        inputs += ["-threads", "2", "-i", OUT / f"{actor}.mp4"]
        tiles.append(f"[{i}:v]scale=640:400:flags=lanczos[t{i}];")
    layout = "|".join(f"{i % 3 * 640}_{i // 3 * 400}" for i in range(9))
    graph = "".join(tiles) + "".join(f"[t{i}]" for i in range(9))
    encode("all", inputs, graph + f"xstack=inputs=9:layout={layout}[movie]", 4500)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actors", nargs="+", choices=[*NAMES, "all", "grid"])
    selected = parser.parse_args().actors
    OUT.mkdir(exist_ok=True)
    for actor in NAMES:
        if "all" in selected or actor in selected:
            pair(actor)
    if "all" in selected or "grid" in selected:
        grid()
