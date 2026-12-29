"""Blender로 원본 GLB에서 골반과 두 발목의 이동을 직접 잰다. 열린 프로젝트와 분리된 새 빈 프로세스에서만 실행한다."""

import bpy
import sys
import json
import math
import numpy as np
from pathlib import Path

here = Path(__file__).resolve().parents[1]
name = sys.argv[-1]
scene = bpy.context.scene
scene.render.fps = 60
meta = json.loads((here / "metrics.json").read_text(encoding="utf8"))
row = next(s for s in meta if s["actor"] == name)
folder = here / row["visit"]
record = json.loads((folder / "town.json").read_text(encoding="utf8"))[name]
model = row["model"]
scale = (
    next(
        float(z.split("=")[1])
        for z in Path("data/models", model + ".tres")
        .read_text(encoding="utf8")
        .splitlines()
        if z.startswith("scale =")
    )
    * record["scale"]
)
path = Path(record["source"].replace("res://", "")).resolve()
bpy.ops.import_scene.gltf(filepath=str(path))
arm = next(o for o in scene.objects if o.type == "ARMATURE")
ad = arm.animation_data_create()
ad.use_nla = False
ad.action = bpy.data.actions["idle"]
a, b = ad.action.frame_range
bones = [
    next(p for p in arm.pose.bones if p.name.endswith(x))
    for x in ["Hips", "LeftFoot", "RightFoot"]
]


def pose(t):
    f = a + (b - a) * t / record["duration"]
    scene.frame_set(math.floor(f), subframe=f - math.floor(f))
    return [list(arm.matrix_world @ pb.head) for pb in bones]


raw = np.array([pose(t) for t in record["time"]]) * scale
world = np.fromfile(folder / (name + ".pose"), "<f4").reshape(
    record["n"] + 1, -1, 4, 3
)[
    :,
    [
        record["bones"].index("mixamorig_" + key)
        for key in ["Hips", "LeftFoot", "RightFoot"]
    ],
    3,
    :,
]


def diameter(x):
    return float(
        np.sqrt(np.max(np.sum((x[:, None, :] - x[None, :, :]) ** 2, axis=2))) * 100
    )


fields = {
    "actor": name,
    "length": record["duration"],
    "file": record["source"],
    "scale": scale,
    "blender": [],
    "godot": [],
}
for side in range(3):
    fields["blender"].append(round(diameter(raw[:, side, :2]), 3))
    fields["godot"].append(round(diameter(world[:, side, ::2]), 3))
print("ORIGINAL", fields, flush=True)
(here / "logs" / ("source_" + name + ".json")).write_text(
    json.dumps(fields, indent=2) + "\n", encoding="utf8"
)
