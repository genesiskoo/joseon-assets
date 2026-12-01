# #1465 화첩 U5 — 벽 족자 소품 장부

정본: joseon-hunters `docs/design/album_usage_2026-11-30.md §2.3` · 생성 규칙 `docs/design/modeling_bible.md`(D-134).

| 물건 | 게임 id | 입력 그림 | 서비스 | 작업 id | 설정 | 결과 면 | 텍스처 | 판정 | 차감 | 잔액(전 → 후) |
|---|---|---|---|---|---|---|---|---|---|---|
| 족자 원화 A | — | Codex image_gen(gpt-5.6-sol) | Codex CLI | — | 1024×1536 | — | — | 후보(뒤 빛 번짐) | 0 | 주간 98% |
| 족자 원화 B | — | Codex image_gen(gpt-5.6-sol) | Codex CLI | — | 1024×1536 | — | — | 추천(깨끗한 바탕) | 0 | 주간 98% |
| 족자 축·테두리 | props/album_scroll | input/album_scroll.png (= jokja_b) | Tripo 웹 HD Model(ego · jaehoi · 공간 88) | 487ba5ac-aa0f-45e5-8b2c-6051cad7d0eb | H3.1 · Ultra Mesh 켬 · Polycount 1,500 · 4K · 조명 지우기 끔 · PBR 끔 · Triangle · Private | Triangle 1,258 / 정점 1,602 | 4K → 반입 512 | **채택** | 50 · 내보내기 0 | 23,055 → 23,005 |

- 예산: 100 크레딧 = 쓸 것 50 + 다시 뽑기 50 — PD 12-01 「전부 추천대로」(지휘 세션이 옮김) · **쓴 것 50 · 다시 뽑기 0**.
- 함정: 패널 Ultra Mesh 스위치가 꺼진 채 남아 있었다 → 대본(`C:\Users\FORYOUCOM\ego\tripo-1465\queue.mjs`)이 설정 불일치로 누르기 전에 멈춤 → 켜는 단계 더해 다시(차감 없음).
- 반입 손질: `albedo_ops shrink 512 --name basecolor` → `normalize`(긴 변 1.9) → `sharpen` 40% · 선명도 13.85 → 18.06(×1.30) · 채도 0.284.
- 반입 검사: model_check WARN(발 높이 — 가운데 원점 · 게임이 상자로 맞춤 · 애니 없음 = 소품) · look_audit 채도 0.292 · 대비 0.214(검은 축 대 밝은 비단 — 밴드 0.20 살짝 넘음) · 텍셀 269/유닛(긴 변 1.9 기준 — 게임 키 ≈1.3이라 실제 ≈390).
- 정규화 모델의 안쪽 비단 판 = 폭 0.478 · 높이 1.372 · 가운데 y −0.063 · 앞면 z +0.03(원화 B 비율로 잼) → `world/wall_scroll.gd` MODEL_PANEL.
- 가운데 비단은 비워 뽑는다 — 그림은 게임에서 화첩 jpg 평면(`world/wall_scroll.gd` Face)을 따로 붙인다.
