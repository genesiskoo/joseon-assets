# #1526 도호 평타 3연타 새 시안 — 쓸고 · 솟고 · 쪼갠다

**바이블 칸** = 인물 동작(D-087) · **서비스** = 없음(Blender 5.3 헤드리스) · **면 수** = 메시 안 건드림 · **예산** = 크레딧 0.

- 키 = 게임 저장소 `tools/plans/doho_slash_1526.json` · 도구 = `tools/blender/slash_keys.py` · 기획 = `docs/design/doho_slash_v1_2026-12-23.md`
- 다시 굽기: `blender --background --python tools/blender/slash_keys.py -- --src=assets/models/doho/doho.glb --out=<glb> --plan=tools/plans/doho_slash_1526.json` → `tools/feel_lab/pack_clip.gd --src=<glb> --clip=attack --fill=attack --name=attack --out=res://tools/feel_lab/clips/doho_attack_slash.res` (attack2 · attack3도)
- `slash.glb` = 실험장 판 `S1526`과 같은 것

## 되풀이
| 판 | 걸린 것 | 고침 |
|---|---|---|
| 1 | 팔이 짧아(0.42m) 주먹이 최대 24.5cm 못 닿음 · 아래팔 비틀림 173° | 주먹 거리 줄임 + 끝 눅임 · 비틀림이 작은 팔꿈치 길 고르기 · 칼이 팔과 한 줄이 되지 않게 35° 세움 |
| 2 | 3타 → 1타 이음새 16°(기준 15) · 되돌림 22% · 2타 왼팔 벌림 40° | 3타 풀기를 일찍·고르게 · 왼 팔꿈치 낮춤 |
| 3 | 3타 앞발 2.5cm 못 닿음 | 뜀 높이 · 발 자리 손봄 |
| 4 | 1타 뒤 칼이 0.5초 서 있음(눈) | 칼이 어깨 뒤로 넘어갔다 2타 자리로 흘러내림 |
| 5 | 2타 검광 접힘 · 아래팔 비틀림 128° | 손·칼 길을 조건 걸고 무작위 탐색 · 3타 되돌림 18.8 → 14.7% |
| 6 | 가린 판독 1차 — 1·2타 짐(「정지 · 뭉침」) | 1타 깊은 내딛기 + 웅크림 · 2타 한 발 서기(학 자세) |
| 7 | 가린 판독 2차 — 게임 화면에서 짐(칼이 얼굴·갓을 가림) | 2타 두 손을 앞 위로 · 3타 정면으로 쪼갬 · 칼날 비틀림 `roll` 칸 |
| 8 | 가린 판독 3차 — 게임 3 대 0 승 · 「끝 0.3초 굳음」 | 풀기 키를 0.75초 넘어까지 늘임(손 정지 최대 10.9%) |
| 9 | 가린 판독 4차 — 게임 2 대 1 승 · 이펙트 없는 화면은 1 대 5 짐 | 여기서 멈추고 PD 판정으로 |
