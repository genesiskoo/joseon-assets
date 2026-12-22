# #1524 도호 평타 손질 — 발 박힘(A) · 무게(B)

**바이블 칸** = 인물 동작(D-087) · **서비스** = 없음(켜진 Blender 5.3.0 + MCP for Blender 애드온 2.11, 이번 실행만 로드 · 포트 19876) · **면 수** = 메시 안 건드림 · **예산** = 크레딧 0.

| 판 | 게임 칸 | 만든 법 | 게임 파일 |
|---|---|---|---|
| A 발 박힘 | attack · attack2 · attack3 | 발이 땅 아래로 내려간 만큼만 두 다리 IK로 올림(`sink`) — 골반·몸통·팔·칼은 원래 키 그대로 | `assets/models/doho/doho_attack{,2,3}_g.res` (기본 값) |
| B 무게 | 같은 셋 | A + 골반 앞뒤·위아래, 몸통 숙임·비틂, 앞발 디딤, 뒤꿈치 층을 얹음 | `tools/feel_lab/clips/doho_attack{,2,3}_weight.res` (실험장 판 `S1524`) |

- 도구 = 게임 저장소 `tools/blender/weight_layer.py` · 값 = `tools/plans/doho_attack_ground_1524.json`(A) · `tools/plans/doho_weight_1524.json`(B).
- 다시 굽기: `blender --background --python tools/blender/weight_layer.py -- --src=assets/models/doho/doho.glb --out=<glb> --plan=<json>` → `tools/feel_lab/pack_clip.gd --src=<glb> --clip=attack --fill=attack --name=attack --out=res://…`
- `ground.glb`는 첫 판이라 클립 이름이 `attack_w` 꼴이다(지금 도구는 원래 이름으로 내보낸다) · `weight.glb` = B 3차(판 S1524와 같은 것) · `doho_weight_1524.blend` = 미리보기 액션 `pv_attack*_0/1`(0 = 옛 · 1 = B 2차)이 든 장면.

## 되풀이
| 판 | 걸린 것 | 고침 |
|---|---|---|
| B 1차 | 1타 뒷발 IK 12.7cm 못 닿음 · 손 멈춤 최대 18.2%(기준 15) | 뒷발 끌림 0.20m · 몸통 정점을 0.33~0.39초로 늦추고 복귀를 0.909초까지 이음 |
| B 2차 | 3타 왼팔 벌림 31°(기준 30) | 3타 선행 비틂 −7 → −3°, 숙임 −8 → −4° |
| B 3차 | 숫자 판정선 전부 통과 | — |
