# #814 10-14 Tripo 소품 6종 반입 — 장부

- 카드: https://github.com/genesiskoo/joseon-hunters/issues/814 (#810 묶음 0-b · 0-c)
- 원본 = Tripo 웹(studio.tripo3d.ai) 내 작업에서 GLB · 텍스처 2K로 내보내기(Pro 무료 · 크레딧 0, 10-19). 생성은 10-14 #762(H3.1 · Ultra · 2K · 삼각 15,000 상한).
- 처리 = `tools/blender/decimate_glb.py --tris=5000 --tex=512`(고사목 3,000 — 들녘 59그루 MultiMesh) → `intake_model.ps1 -Budget prop`
- 규격 = `art_3d_pipeline.md §5.4` 소품 — 삼각형 1,000~5,000 · 주 텍스처 ≤ 512

| 물건 | 게임 id | Tripo 이름 | Tripo 작업 id | 원본 삼각형 | 반입 삼각형 | 줄인 비율 | look_audit |
|---|---|---|---|---:|---:|---:|---|
| 성문 | props/fort_gate | stone archway 3d model | ded7d53f-6265-49d8-8f72-1e970558e9ce | 13,479 | 5,000 | 37% | OK |
| 5층 석탑 | props/stone_pagoda | stone pagoda 3d model | 35a928b3-d539-4552-a252-778ac6bb01ac | 12,863 | 4,999 | 39% | OK |
| 당간지주 | props/flag_pillar | stone column 3d model | 8da3b28e-c6af-4b7b-8b96-444bd66d2261 | 14,390 | 5,000 | 35% | OK |
| 봉수대 | props/beacon_tower | ancient ruins 3d model | 589d7f05-09e3-48a2-afa9-b423306bba41 | 14,436 | 4,999 | 35% | OK |
| 돌 제단 | props/altar | stone table 3d model | 3cf25642-71cc-4e56-8e40-5067eb33f7ee | 14,686 | 4,999 | 34% | OK |
| 고사목 | props/dead_tree | dead tree 3d model | 2dc0c7de-888d-40ab-bdaa-086e4912a7fb | 14,636 | 3,000 | 20% | 채도 0.055(배경 밴드 0.12 아래 — 경고만) |

- 당간지주 작업 id는 10-14 장부(tripo_gumiho_1012)에 빠져 있던 것 — 10-19 웹 목록에서 찾았다.
- 파일: `tripo_web/<id>.glb`(내보낸 원본 · 1.7~2.0MB) · `game/<id>.glb`(줄인 반입본).
- `game/` GLB는 반입 뒤 두 가지를 더 고쳤다(JSON만 · BIN 그대로): 그림 이름 = `basecolor`(Godot가 꺼내는 텍스처 = `<id>_basecolor.jpg` — Tripo 이름의 + 기호 빼기) ·
  고사목 재질 양면(doubleSided — TreeFade 옅게 재질의 조건, 소나무 모델과 같다).
- 게임 커밋 7cdd1bf4 (claude/814-tripo-props). 시험: 단위 150 PASS · e2e field_layout · field2_layout · dungeon_layout · room_props · beomgul_walk · bongmil_walk · boss_jangsanbeom · walk_audit PASS.
- 게임 맞춤(코드): 석탑 · 당간지주 = 막는 칸 상자에 꼭(당간지주 90° 돌림 — 모델 두 기둥이 z로 나란) · 봉수대 = 넓이 4.2 지키고 키는 모델 비율(2.35) ·
  제단 = 덮개돌 윗면 0.87(향로 자리) · 윗면 그릇 · 돌 잘라 냄 · 고사목 = 줄기 밑동 맞춤 · 키만 · 숯빛으로 눌러 어둡게 ·
  성문 = 이맛돌 자리에 문 한 덩어리(바깥 끝 9.55 · 윗면 4.3) · 문 위 들보 가운데만 가로로 늘임(기둥은 제 막는 칸 위) · 기둥 메시는 안 그림.

## 다시 줄이기 (2026-11-16 · 게임 #1217)

- 원인: 옛 `decimate_glb.py`가 점을 안 합치고 감량해 UV 섬마다 틈이 벌어졌다 — 원본 열린 변 0~0.3% → 게임 판 18.9~62.8% (#1382 진단).
- 고침: 같은 원본 · 같은 목표 삼각형 · 텍스처 512로 점 합치기 감량(`merge_vertices`) → 열린 변 0~0.8% · 모양 상자 같음(고사목만 3%) · 재질 이름 · 양면 값은 옛 게임 판에서 옮김.
- 예외: 옛 주막 터 초가(ruined_hut)는 점 합치기 판이 지붕에 큰 삼각형을 만들어(5,272△) 옛 판 그대로.
- 크레딧 0.
