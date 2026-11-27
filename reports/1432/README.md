# #1432 Steam 트레일러 1차 — 확정 2026-11-27 (시안 8)

게임플레이 60초. 곡 = Suno A1 · 자막 = 한국어 + 영어 · 음성 = 한국어(게임 대사 그대로).
구성 · 카메라 규칙 · 판정 줄기의 정본 = 게임 저장소 `docs/design/trailer_research_2026-11-27.md §5`.

## 큰 파일 (git 밖 — #579)

| 파일 | 크기 | sha256 | 자리 |
|---|---|---|---|
| `JoseonHunters_trailer_v1_1080p60.mp4` (확정본) | 161,206,914 B | `8796b288b165b5acb16551dd4d3aea5a5e5fab34a06923bf77cfa1b7213d1cae` | 구글 드라이브 `조선헌터스/JoseonHunters_raw/1432/`(비공개) · 사본 `D:\joseon_archive\2026-11-27\trailer_1432\` |
| `A1_919da79c.wav` (곡) | 11,533,818 B | `4e131692df04752f5ff604a4269cf11e60e04a655a7ec1cd7dafb7c76ff0152e` | 드라이브 같은 폴더 · 이 폴더 `music/`(추적 안 함) |
| 촬영 원본 `raw4`~`raw8` · `raw_title` (Movie Maker 1080p60 AVI) | 약 8.4 GB | — | `D:\joseon_archive\2026-11-27\trailer_1432\` 만 |

확정본 규격: 60.0초 · 1920×1080 · 60fps · H.264 High(약 21.5 Mbps) · BT.709 제한 범위 · AAC 320k 48kHz 스테레오 · -14.0 LUFS · 피크 -1.5 dBFS.

## tools/

- `trailer.py` — 편집 도구(계획 json → mp4). 컷 · 속도 · 밝기 · 카메라(`cam`) · 자막 · 음성 · 곡 · 소리 크기 맞춤. 설명은 파일 머리.
- `mkplan8.py` + `blitz8.json` + `hits.py` → `plan_v8.json` = **확정 계획**. 촬영 원본은 위 보관 폴더를 읽는다.
- `plan_v1`~`plan_v7.json` · `mkplan7.py` · `blitz7.json` — 지난 시안 기록(경로가 그때 세션 임시 폴더라 다시 돌릴 수는 없다).

다시 뽑기:

```
python tools/mkplan8.py
python tools/trailer.py tools/plan_v8.json out.mp4            # --preview = 빠른 인코드
```

촬영을 다시 하려면 게임 저장소에서 `python tools/capture_slice.py --scenario _trailer_capture --fps 60 --out <폴더> --user-args=--capture-only=<title|talk|combo>`.
