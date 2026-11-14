# #1081 마을 집 세 채 — 장부

- 카드: https://github.com/genesiskoo/joseon-hunters/issues/1081 · 사양 = 카드 본문(D-114 예외: 집 단위 정지 모델 = Tripo 웹) · 소진 계획 #1308(`docs/design/tripo_burn_2026-11-14.md`)
- 자리: 지금 셋 다 `giwa.glb` 배율만 다름(`world/hanok.gd`) — 무당 신당(HouseC) · 김 영감 점방 · 촌장댁
- 서비스 = Tripo 웹 H3.1 · Triangle 12,000 · Ultra · 2K · PBR 끔 · Remove Lighting · Private · 리깅 없음

## 원화 (Codex CLI · gpt-5.6-sol · 11-14 · 크레딧 0)

참조 = `town_big_316/concept/giwa_b.png`(화풍·각도만) · 문장 = `concept/<이름>_prompt.txt`

| 집 | 파일 | 모양 |
|---|---|---|
| 신당 | `concept/shindang.png` | 작은 기와 한 칸 · 금줄 + 흰 종이 · 오색 천(기둥) · 제상 + 놋그릇 · 돌 기단 |
| 점방 | `concept/jeombang.png` | 초가 · 덧문 판(몇 장 떼어 기댐) · 거적 차양 · 진열 마루(가마니 · 독 · 굴비 · 마늘) |
| 촌장댁 | `concept/chonjang.png` | 솟을대문 + 양쪽 담 · 뒤에 안채 기와 · 돌 담장 |

PD 11-14 「추천대로」(#1308 남은 425 안 ③) — 원화는 카드 사양과 맞아 판정판 없이 바로 생성(다시 뽑기 여유 145 남김).

## 3D (Tripo 웹)

| 집 | 작업 id | 차감 | 잔액 | 결과 |
|---|---|---:|---:|---|
| 신당 | `347e5661-f037-4c37-b713-09b43601e2a2` | 40 | 265 → | Triangle 10,442 · 정점 8,742 |
| 점방 | `3ac54645-204d-4d18-94f4-873d98d180ad` | 40 | | Triangle 10,557 · 정점 9,810 |
| 촌장댁 | `3390a9d6-6611-47c4-af56-224780506d89` | 40 | → 145 | Triangle 11,299 · 정점 9,144 |

미리보기 = joseon `docs/art/1308_tripo_burn/tripo_extra_5.jpg`.

## 다음 (리셋 뒤 · 크레딧 0)
내보내기 GLB 2K → `albedo_ops.py shrink` → 색 맞춤(#316 규칙) → 크기 맞춤(바닥 y0 · 높이 규약) → `intake_model.ps1 -Budget prop` → `hanok.gd` 연결 → 같은 자리 전후 사진 → PD 「합쳐」. 면 수는 반입 상한(카드: 착수 때 정함) 넘으면 Tripo Retopo가 아니라 반입 손질에서.
