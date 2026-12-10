# #1376 짙은 안개 — 전/후 세로 영상 (개발일지 소재 · 보드 #1500)

짙은 안개 술법이 **흰 덩이로 혼자 밝고, 안개 속 적 그림자가 새파란 줄로 보이던 것**을 고친 #1376의 전/후 비교.
위 = 고치기 전, 아래 = 고친 뒤. 같은 대본 · 같은 자리 · 같은 카메라 · 같은 프레임.

| 파일 | 무대 | 길이 |
|---|---|---|
| `fog_grass_before_top_after_bottom.mp4` | 밤 들녘 풀밭 | 8.1초 |
| `fog_cave_before_top_after_bottom.mp4` | 굴 1층 | 8.1초 |
| `fog_day_before_top_after_bottom.mp4` | 대낮 꽃무덤 | 8.1초 |
| `fog_sheet_before_top_after_bottom.jpg` | 세 무대 한 장(안개 쓴 뒤 약 2.5초) | — |

- 형식: 1080×1920 · 60fps · H.264 · 소리 없음. 위아래 칸은 각 1080×960(세로 원본의 y 255~1215).
- 영상 차례: 0~1.5초 적 무리만 → 1.5초에 안개 → 6초 유지 → 걷힘.
- 전 = 게임 저장소 `dd462fc0f`(#1376 첫 커밋 `9fc2a88a6`의 부모) · 후 = `3675ba8cd`(#1376 착륙 커밋).
- 촬영 2026-12-11 · Godot 4.7 Movie Maker(`--write-movie --fixed-fps 60`, 창 1080×1920) · HUD 끔 · 개발 표식 없음 · 카메라 배율 1.0 · 적 일곱(시험용 무리).
- 큰 원본(전·후 따로 crf 14 · avi)은 git에 없다 — PC `C:\workspace\joseon-sns\drafts\2026-12-11_devlog_fog1376_motion\`(`assets/` · `raw/`).

## 휴대폰 크기 가시성 (대본 전 관문)

390px 폭 · 6Mbps로 줄인 뒤, 안개가 깔린 구간(3~7초)에서 전·후를 30px 칸으로 비교한 값(`tools/visibility_measure.py`).

| 무대 | 가장 다른 칸 밝기 차(중앙) | ΔE(중앙) | 밝기 차 10 넘는 칸 |
|---|---|---|---|
| 밤 들녘 | 158.4 | 65.6 | 40% |
| 굴 | 106.2 | 49.2 | 38% |
| 대낮 | 124.2 | 52.0 | 40% |

같은 도구로 잰 옛 영상: #906 가까이 48.4 · #906 게임 거리 20.9 · #1367 SIDE 18.4(ΔE 8.1). 이 도구는 PC에서 다시 쓴 것이라 박스 기록의 기준선(5.5~7)과 숫자가 그대로 맞지는 않는다 — 옛 영상과 나란히 놓고 본다.

## 다시 찍는 법

`tools/_devlog_fog_shoot.gd`를 두 작업 트리의 `tests/e2e/scenarios/`에 복사하고 `e2e_runner.gd` SCENARIOS에 한 줄 등록(커밋하지 않는다). 전 자리에는 `3675ba8cd`의 `_skill_stage_audit.gd`도 복사한다(대낮 무대 칸). 세로 해상도는 자리의 `override.cfg`에 `window_width_override.movie=1080` · `window_height_override.movie=1920`. 그다음 `tools/shoot.ps1 -Side before|after -Stage grass|cave|day`.

## 남은 것(영상에도 보임)

고친 뒤에도 반투명한 안개 입자와 캐릭터 그림자가 겹치는 자리에 옅은 파랑이 조금 남는다 — 「완전히 없앴다」고 쓰지 않는다.
