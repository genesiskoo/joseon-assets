"""재생된 못골과 공유 배역의 바인드 메시를 전후 같은 60Hz 간격으로 비교한다."""

import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here.parent / "tools"))
from measure import analyze, matrices  # noqa: E402


def joints(folder, actor, m):
    rig = matrices(np.fromfile(folder / (actor + ".pose"), "<f4")).reshape(
        m["n"] + 1, -1, 3, 4
    )

    def joint(name):
        return rig[:, m["bones"].index("mixamorig_" + name), :, 3]

    knees = []
    for side in ["Left", "Right"]:
        top, knee, foot = [joint(side + b) for b in ("UpLeg", "Leg", "Foot")]
        a, b = knee - top, foot - knee
        c = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))
        knees.append(np.degrees(np.arccos(np.clip(c, -1, 1))))
    angles = np.array(knees)
    return dict(
        knee_flex_deg=[round(float(v), 3) for v in [angles.min(), angles.max()]],
        knee_step_deg=round(float(abs(np.diff(angles)).max()), 3),
    )


def read(stage):
    rows = []
    for tag in ("first", "late"):
        folder = here / stage / tag
        if stage == "before" and tag == "late" and not folder.exists():
            folder = here.parent / tag
        data = json.loads((folder / "town.json").read_text(encoding="utf8"))
        for actor, m in data.items():
            row = analyze(folder, actor, m)
            if m["n"] == 920:
                row.update(joints(folder, actor, m))
            rows.append(row)
    (here / (stage + ".json")).write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    return rows


def main():
    if "--cached" in sys.argv:
        old, new = [
            json.loads((here / (name + ".json")).read_text(encoding="utf8"))
            for name in ("before", "after")
        ]
    else:
        old, new = read("before"), read("after")
    assert len(old) == len(new) == 27
    checks = {}
    for r, s in zip(old, new):
        assert (r["actor"], r["model"], r["visit"], r["n"]) == (
            s["actor"],
            s["model"],
            s["visit"],
            s["n"],
        )
        if r["n"] != 920:
            assert s == r, s["actor"]
            continue

        def pair(k):
            return max(s[x][k] for x in ("left", "right"))

        def slip(row):
            return max(row[x]["slip_025"] for x in ("left", "right"))

        floor = max(abs(y) for side in ("left", "right") for y in s[side]["bottom"])
        print(
            s["actor"],
            s["visit"],
            "slide",
            slip(r),
            slip(s),
            "sole",
            pair("sole_xz"),
            "floor",
            floor,
            "pelvis",
            s["pelvis"],
            "head",
            s["head"],
            "knees",
            s["knee_flex_deg"],
            "step",
            s["knee_step_deg"],
            "seam",
            pair("seam"),
            flush=True,
        )
        checks[(s["actor"], s["visit"])] = (
            floor <= 0.5
            and pair("sole_xz") <= 0.5
            and slip(s) < 0.5
            and s["air_frames"] == 0
            and s["root_shift"] == s["root_y"] == s["yaw_deg"] == 0
            and 2 < s["pelvis"] < 9
            and pair("seam") <= 0.01
            and s["knee_step_deg"] < 1.0
        )
    assert len(checks) == 19
    assert all(checks.values()), [k for k, v in checks.items() if not v]
    print("PASS 19 affected, 8 controls")


if __name__ == "__main__":
    main()
