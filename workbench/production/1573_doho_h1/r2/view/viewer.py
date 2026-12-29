"""도호 원화와 신규 2종, 비교 원본을 내장한 오프라인 검수 화면 제작기."""
import argparse
import base64
import html
import json
import struct
from pathlib import Path


HERE = Path(__file__).resolve().parent


def glb_info(path):
    body = path.read_bytes()
    if len(body) < 28:
        raise ValueError(f"GLB 헤더가 없습니다. {path}")
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", body)
    if (magic, version, size, kind) != (b"glTF", 2, len(body), b"JSON") or n > size - 28:
        raise ValueError(f"GLB 2.0 형식이 아닙니다. {path}")
    doc = json.loads(body[20:20 + n])
    for source in doc.get("images", []) + doc.get("buffers", []):
        if source.get("uri") and not source["uri"].startswith("data:"):
            raise ValueError(f"외부 파일을 GLB에 먼저 포함해 주세요. {path}")
    if not doc.get("meshes"):
        raise ValueError(f"메시가 없습니다. {path}")
    unsupported = {"KHR_draco_mesh_compression", "EXT_meshopt_compression",
                   "KHR_texture_basisu"} & set(doc.get("extensionsRequired", []))
    if unsupported:
        raise ValueError(f"일반 GLB로 다시 내보내세요. {path} {sorted(unsupported)}")
    return body


def keyart_uri(path):
    body = path.read_bytes()
    if body.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif body.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif body.startswith(b"RIFF") and body[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ValueError(f"원화는 PNG, JPEG 또는 WEBP 파일이어야 합니다. {path}")
    return f"data:{mime};base64," + encode(body)


def encode(b):
    return base64.b64encode(b).decode("ascii")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name, helptext in [("hero", "원화 자세 GLB"), ("game", "게임 시안 GLB"),
                           ("art", "기준 원화"), ("output", "출력 HTML")]:
        p.add_argument(name, type=Path, help=helptext)
    p.add_argument("--tripo",type=Path,required=True,help="읽기 전용 비교 GLB")
    p.add_argument("--previous",type=Path,nargs=2,required=True,help="1차 원화 자세 GLB와 게임 시안 GLB")
    a = p.parse_args()
    if a.output.suffix.lower() != ".html" or a.output.resolve() in (
            a.hero.resolve(), a.game.resolve(), *(p.resolve() for p in a.previous), a.tripo.resolve(), a.art.resolve(), HERE / "template.html"):
        p.error("입력 경로와 다른 새 .html 파일을 지정하세요.")
    source = (HERE / "template.html").read_text(encoding="utf-8")
    bundle = (HERE / "viewer.bundle.js").read_text(encoding="utf-8")
    if "</script" in bundle.lower():
        raise ValueError("스크립트 안의 닫기 태그를 이스케이프해 주세요.")
    models = [glb_info(a.hero), glb_info(a.game)]
    fields = {
        "NAME0": "doho_hero_v2.glb",
        "PREV_HERO": encode(glb_info(a.previous[0])),
        "PREV_GAME": encode(glb_info(a.previous[1])),
        "NAME1": "doho_game_v2.glb",
        "FRONTEND": bundle,
        "ART": keyart_uri(a.art),
        "HERO": encode(models[0]),
        "GAME": encode(models[1]),
        "TRIPO": encode(glb_info(a.tripo)),
        "NAME2": html.escape(a.tripo.name,quote=True),
    }
    for name, value in fields.items():
        token = "@@" + name + "@@"
        if source.count(token) != 1:
            raise ValueError(f"뷰어 틀의 대체 위치를 확인하세요. {name}")
        source = source.replace(token, value)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(source, encoding="utf-8", newline="\n")
    print(a.output.resolve(), a.output.stat().st_size, "B")


if __name__ == "__main__":
    main()
