"""#1563의 로컬 촬영본과 보고서를 대조하고 원본 해시 목록을 갱신한다."""
import csv
import hashlib
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parents[1]
D = R / "data"


def read(path):
    return json.loads((D / path).read_text(encoding="utf8"))


def rows(path):
    with (R / path).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def table(path, header, values):
    with (R / path).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(values)


loops = []
for path in sorted((D / "blender").glob("*.json")):
    for name, clip in read(path)["clips"].items():
        if "seam_deg" in clip:
            angle, cm = clip["seam_deg"], clip["seam_hip_cm"]
            loops.append([path.stem, name, angle, cm, int(angle > 3 or abs(cm) > 1)])
assert len(loops) == 105 and sum(row[-1] for row in loops) == 12
table("data/original-loops.csv", ["원본", "동작", "회전 도", "골반 cm", "조사 대상"], loops)
assert not any(e["unweighted"] or e["diff"] for e in read("blender_summary.json"))
clips = rows("clips.csv")
site = (R / "index.html").read_text(encoding="utf8")
paths = {r["사진"] for r in clips}
assert len(paths) == len(clips) == 455 and all(p in site for p in paths)
assert paths == {p.relative_to(R).as_posix() for p in (R / "shots").glob("*.jpg")}
assert {Path(p).stem for p in paths} == set(read("shot_check.json"))
for row in clips:
    assert row["사진"] == f"shots/{row['모델']}__{row['동작']}.jpg"
    paths.add("data/" + row["모델"] + ".sample.json")
    paths.add("data/" + row["모델"] + ".model.json")
site_template = (R / "scripts/site.html").read_text(encoding="utf8")
paths.update(re.findall(r"""['"]((?:raw/|data/)?\w[\w.-]*\.(?:json|csv|log|md))['"]""", site_template))
for p in sorted(paths):
    assert (R / p).is_file() and (R / p).stat().st_size, p
assert len(rows("data/gait_steady.csv")) == 88 and len(rows("transitions.csv")) == 52
assert len(rows("data/spell_routes.csv")) == 41
assert len(read("catalogue-yacha-check.json")["errors"]) == 111
assert read("catalogue-checks.json")["errors"] == read("catalogue-yacha-check.json")["errors"]
log = (R / "raw/scenarios_final.log").read_text(encoding="utf8")
tests = re.findall(r"^E2E (\w+) PASS \(검사 (\d+)\)", log, re.M)
assert len(set(n for n, _ in tests)) == len(tests) == 16 and sum(int(n) for _, n in tests) == 449
assert "재검 중 문제 []" in (R / "raw/basic.log").read_text(encoding="utf8")
table("data/scenarios.csv", ["시나리오", "통과한 검사 수"], tests)
files = []
for base in ("shots", "data", "raw", "scripts"):
    for file in sorted((R / base).rglob("*")):
        if not file.is_file() or "__pycache__" in file.parts:
            continue
        files.append((file.relative_to(R).as_posix(), file.stat().st_size,
                      hashlib.sha256(file.read_bytes()).hexdigest()))
table("evidence.csv", ["상대 경로", "바이트", "SHA256"], files)
print("검증 통과", len(paths), "개 연결 대상,", len(files), "개 근거 파일,", sum(n for _, n, _ in files), "바이트")
