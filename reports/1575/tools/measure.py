"""#1575 · Godot의 실제 바인드 행렬과 자세를 이용한 양발 접지 점검. 단위 cm."""

import sys
import json
from pathlib import Path
import numpy as np
from scipy.spatial.distance import pdist

here = Path(__file__).resolve().parents[1]


def norm(k):
    return (
        k.lower().replace("mixamorig_", "").replace("mixamorig:", "").replace("_", "")
    )


def cm(x):
    return round(float(x) * 100, 3)


def span(p):
    return cm(pdist(p[:, [0, 2]]).max())


def matrices(values):
    # Godot이 기저의 세 열, 마지막으로 원점을 보낸다.
    return values.reshape(-1, 4, 3).transpose(0, 2, 1)


def analyze(folder, label, meta):
    n = meta["n"]
    names = [norm(k) for k in meta["bones"]]

    def idx(*opts):
        for key in opts:
            if key in names:
                return names.index(key)
        raise ValueError((label, opts, names))

    time = np.array(meta["time"])
    rig = matrices(np.fromfile(folder / (label + ".pose"), dtype="<f4")).reshape(
        n + 1, len(names), 3, 4
    )
    assert time.shape == (n + 1,) and np.isfinite(rig).all()
    if not meta["frozen"]:
        assert (
            np.max(
                abs(
                    (np.diff(time) + meta["duration"] / 2) % meta["duration"]
                    - meta["duration"] / 2
                    - 1 / 60
                )
            )
            < 0.00005
        )
    else:
        assert np.ptp(time) < 0.0001
    root = np.array(meta["root"])
    hips = rig[:, idx("hips", "hip", "pelvis", "root", "bip001pelvis"), :, -1]
    head = rig[:, idx("head", "bip001head"), :, -1]
    result = dict(
        visit=folder.name,
        actor=label,
        name=meta["label"],
        model=meta["id"],
        clip=meta["clip"],
        n=n,
        frozen=meta["frozen"],
        root_shift=span(root),
        root_y=cm(np.ptp(root[:, 1])),
        yaw_deg=round(float(np.degrees(np.ptp(meta["yaw"]))), 5),
        pelvis=span(hips),
        head=span(head),
        pelvis_y=cm(np.ptp(hips[:, 1])),
    )
    coords = []
    for item in meta["surfaces"]:
        bindex = np.array(item["bones"])
        assert bindex.min() >= 0
        with (folder / item["file"]).open("rb") as f:
            inv = matrices(np.fromfile(f, "<f4", 12 * len(bindex)))
            pts = np.fromfile(f, "<f4", item["vertices"] * 3).reshape(-1, 3)
            ids = np.fromfile(f, "<i4", item["weights"]).reshape(len(pts), -1)
            ws = np.fromfile(f, "<f4", item["weights"]).reshape(ids.shape)
            assert not f.read() and np.all(ws.sum(1) > 0.95)
        ws /= ws.sum(1, keepdims=True)
        p = np.einsum("vkij,vj->vki", inv[ids, :, :3], pts) + inv[ids, :, 3]
        locals4 = (
            np.concatenate((p, np.ones((*ids.shape, 1), dtype=np.float32)), axis=-1)
            * ws[:, :, None]
        )
        bones = bindex[ids]
        top = bones[np.arange(len(pts)), ws.argmax(1)]
        # 아래 다리와 발에 주로 묶인 정점을 좌우로 나눈다.
        cut = np.array(
            [
                any(
                    token in names[k]
                    for token in ["foot", "ankle", "toe", "calf", "shin", "leg"]
                )
                and "upleg" not in names[k]
                for k in top
            ]
        )
        for side, terms in enumerate(
            [("left", "l", "bip001l"), ("right", "r", "bip001r")]
        ):
            mask = cut & np.array([names[k].startswith(terms) for k in top])
            if not mask.any():
                continue
            live = bones[mask]
            local = locals4[mask]
            active, lut = np.unique(live, return_inverse=True)
            packed = np.zeros((len(live), len(active), 4), dtype=np.float32)
            np.add.at(
                packed, (np.arange(len(live))[:, None], lut.reshape(live.shape)), local
            )

            def skin(rigset, packed):
                mats = (
                    rigset[:, active].transpose(0, 2, 1, 3).reshape(len(rigset) * 3, -1)
                )
                return (
                    (mats @ packed.reshape(len(packed), -1).T)
                    .reshape(len(rigset), 3, -1)
                    .transpose(0, 2, 1)
                )

            sample = skin(rig[::10], packed)
            keep = sample[:, :, 1].min(0) < meta["floor"] + 0.16
            if keep.any():
                coords.append((side, skin(rig, packed[keep])))
    low = []
    traces = []
    for side, key in enumerate(("left", "right")):
        xyz = np.concatenate([p for s, p in coords if s == side], axis=1)
        y = xyz[:, :, 1] - meta["floor"]
        minimum = y.min(1)
        low.append(minimum)
        # 매 프레임 바뀌는 최저점 대신 같은 밑창 정점 집합의 중심을 추적한다.
        median = np.median(y, axis=0)
        track = xyz[:, median < median.min() + 0.012, :].mean(1)
        traces.append(track)
        ankle = rig[
            :,
            idx(
                key + "foot",
                key[0] + "foot",
                key + "ankle",
                key[0] + "ankle",
                "bip001" + key[0] + "foot",
            ),
            :,
            -1,
        ]
        thigh = rig[:, idx(key + "upleg", key[0] + "thigh"), :, -1]
        knee = rig[:, idx(key + "leg", key[0] + "calf"), :, -1]
        segments = [thigh - hips, knee - thigh, ankle - knee]
        length_change = [cm(np.ptp(np.linalg.norm(b, axis=1))) for b in segments]
        # 같은 밑창 한 점이 0.25초 내내 지면 위아래 1cm 안에 있을 때만 미끄럼으로 센다.
        near = np.abs(y) <= 0.010
        stable = np.logical_and.reduce([near[k : k + n - 14] for k in range(16)])
        delta = xyz[15:] - xyz[:-15]
        h = np.sqrt(delta[:, :, 0] ** 2 + delta[:, :, 2] ** 2)
        dist = np.where(stable, h, -1)
        fi, vi = np.unravel_index(dist.argmax(), dist.shape)
        result[key] = dict(
            bottom=[cm(minimum.min()), cm(minimum.max())],
            peak_time=round(time[minimum.argmax()], 3),
            leg_length_change=length_change,
            ankle_xz=span(ankle),
            sole_xz=span(track),
            sole_points=int((median < median.min() + 0.012).sum()),
            slip_025=cm(dist.max()) if stable.any() else None,
            slip_at=round(time[fi], 3) if stable.any() else None,
            seam=cm(np.linalg.norm(track[0] - track[-1])),
        )
    floor = np.minimum(*low)
    both = (traces[0] + traces[1]) * 0.5
    yaw = meta["yaw"][0]
    axis = [np.cos(yaw), 0, -np.sin(yaw)]
    forward = [np.sin(yaw), 0, np.cos(yaw)]
    lateral = both @ axis
    depth = both @ forward
    k1, k2 = int(lateral.argmin()), int(lateral.argmax())
    spacing = np.linalg.norm((traces[0] - traces[1])[:, [0, 2]], axis=1)
    result["pair"] = dict(
        spacing=[cm(spacing.min()), cm(spacing.max())],
        shared_span=span(both),
        side=cm(np.ptp(lateral)),
        front=cm(np.ptp(depth)),
        corr_xz=round(
            float(np.corrcoef((traces[0] @ axis), (traces[1] @ axis))[0, 1]), 3
        )
        if np.ptp(lateral) > 1.0e-5
        else None,
        apart=span(traces[0] - traces[1]),
        side_times=[round(float(time[k]), 3) for k in [k1, k2]],
    )
    result.update(
        low_range=[cm(floor.min()), cm(floor.max())],
        air_frames=int(np.sum(floor[:-1] > 0.01)),
    )
    return result


def main():
    table = []
    for key in sys.argv[1:] or ("first", "late"):
        folder = here / key
        data = json.loads((folder / "town.json").read_text(encoding="utf8"))
        for label, meta in data.items():
            r = analyze(folder, label, meta)
            table.append(r)
            left, right = r["left"], r["right"]
            print(
                key,
                r["name"],
                r["low_range"],
                left["bottom"],
                right["bottom"],
                left["sole_xz"],
                right["sole_xz"],
                left["slip_025"],
                right["slip_025"],
                r["pelvis"],
                r["head"],
                r["air_frames"],
                flush=True,
            )
    (here / ("metrics.json" if not sys.argv[1:] else "scratch.json")).write_bytes(
        (json.dumps(table, ensure_ascii=False, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    main()
