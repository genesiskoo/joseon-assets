# #1449 화첩 연재 — 게임 속 요괴 촬영 원본

- 대본 = 게임 저장소 `tests/e2e/scenarios/_album_clip.gd` (all 밖) · 찍기 = `python tools/capture_slice.py --scenario _album_clip --out <폴더>` (Movie Maker 1080p 30fps · 게임 소리 포함)
- 한 장만 다시 = `--user-args "--clip=gaksi"` (ssireum · jangsanbeom · gaksi · geomi · neok · okjol)
- 연재에 쓰는 5초본(1280 · 페이드) = `showcase/<문제 날>_album-NN-*/NN_answer_ingame.mp4` — 이 폴더는 자르기 전 원 촬영(5.2~6.9초 · 1080p 원본을 1280 crf 24로 눌러 담음 — 1080p가 필요하면 위 명령으로 다시 찍는다)
- ssireum = 연출 촬영: 도깨비는 아직 게임 마을에 서 있지 않다(#584 반입 대기) — 모델만 못골에 세워 웃게 했다

| 파일 | 크기 | SHA256 앞 16 |
|---|---|---|
| `takes/ssireum.mp4` | 939 KB | `56be40c2feb17118` |
| `takes/jangsanbeom.mp4` | 568 KB | `64619c0e7f50ff04` |
| `takes/gaksi.mp4` | 1380 KB | `a4971afccf5b8af8` |
| `takes/geomi.mp4` | 746 KB | `2c11149c98712fc0` |
| `takes/neok.mp4` | 1081 KB | `39a61564a96fdc6e` |
| `takes/okjol.mp4` | 1083 KB | `cfed73f3891e277c` |

## 연재 일정 · 올리는 차례 (PD 2026-12-01 「추천대로」)

주 2회 화·금 저녁 8시(KST) 문제 → 다음 날 저녁 8시 답. 공개 저장소라 **회마다 둘로 나눠 push** — 문제 날 = `NN_question.jpg`만 · 답 날 = 대조판 · 움짤 · README.

| 회 | 폴더 | 문제 | 답 |
|---|---|---|---|
| 1 | `showcase/2026-12-08_album-01-ssireum` | 12-08 (화) | 12-09 (수) |
| 2 | `showcase/2026-12-11_album-02-songha-maengho` | 12-11 (금) | 12-12 (토) |
| 3 | `showcase/2026-12-15_album-03-wolha-jeongin` | 12-15 (화) | 12-16 (수) |
| 4 | `showcase/2026-12-18_album-04-chochung-subak` | 12-18 (금) | 12-19 (토) |
| 5 | `showcase/2026-12-22_album-05-miindo` | 12-22 (화) | 12-23 (수) |
| 6 | `showcase/2026-12-25_album-06-siwang` | 12-25 (금) | 12-26 (토) |

- 1회 씨름 움짤 = 연출 촬영 그대로 씀 · 4회 초충도 사진 = 공공누리 제1유형 출처 표시 그대로 (PD 12-01)
- 게시 = PD 「올려」 뒤에만 — 글 = 게임 저장소 `devlog/drafts/<날짜>-album-NN-q|a.md` → `python devlog/scripts/post_to_threads.py`
- `showcase/README.md` 타임라인 절은 1회 답 날 push 때 더한다(먼저 더하면 답이 보인다)
