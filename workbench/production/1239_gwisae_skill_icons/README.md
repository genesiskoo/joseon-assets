# #1239 귀새 스킬 아이콘 24 — 도호 아이콘 대역 교체

- 생성: Codex CLI 내장 image_gen (`codex exec -m gpt-5.6-sol`, 2026-11-11) · 원본 1254×1254 RGB · 저장소 밖 scratchpad에서 돌림.
- 결: #1157 도호 v3 아이콘 지시문을 그대로 잇는다(`slots.py` COMMON). 참조 = 귀새 G02 원화(왼쪽 인물만) · #498 승인 붓 원화 · 도호 아이콘 thrust · shadow_blade · scatter.
- 귀새는 늘 그 트리의 탈을 쓴다(맨얼굴 금지): 각시탈(흰 · 감은 초승달 눈 · 붉은 점) · 양반탈(황갈 · 웃는 턱 탈) · 노장탈(검정 · 흰 점).
- 트리 색 줄: 각시 = 검보라 살 먹 · 양반 = 홍사 진홍 실 + 강철 · 노장 = 인주 도장 + 금니(처형만).
- 칸마다 한 장: **액티브 = A(인물 중심) · 패시브 = B(큰 모티프)** — PD 11-11 「추천대로 섞어서」.

## 과정
1. 시범 6장(깨끼 A · 겹살 B · 부채 칼 B · 호통 A · 점찍기 B · 막 내림 A) → `trial_6.jpg`.
2. PD 「추천대로 섞어서」 → 나머지 18 + 흠 셋 다시(부채 칼 B → A · 호통 배경 어둡게 · 점찍기 B → A). COMMON에 「배경 어둡게 · 모서리까지 채움」 추가.
3. 부채 칼 · 판 벌이기의 양반탈이 웃는 맨얼굴처럼 보여 「나무 탈 테두리 · 결 · 따로 붙은 턱」 지시를 더해 한 번 더(옛 판 = `raw/alt/*_v1.png`). 옛 시범 = `raw/pilot_v1/`.
4. 생성 합 29장 · Codex 주간 사용 76% → 77%.

## 파일
- 지시문 = `prompts/<A|B>_<id>.txt` (`python slots.py`) · 축소 = `exports/<A|B>_<id>_{128,64,40}.png` (`pack.py` — 가운데 정사각 → LANCZOS) · SHA = `outputs.json`.
- 비교판 = `board24.jpg` (`python board24.py`) · 반입 = `intake.py` → 게임 `assets/sprites/ui/icons_a/skills/<id>.png` 바이트 그대로 + `data/skills/gwisae/<id>.tres` icon 교체 · 게임 SHA = `adopted.json` (= 게임 `tests/test_gwisae_skills.gd` GW_ICONS).
- 원본 `raw/` (≈ 71MB)은 저장소에 넣지 않는다(#579, 카드 합 ≥ 50MB · `.gitignore`) — 드라이브 `JoseonHunters_raw/1239/`로 옮길 몫. 원본 SHA = `outputs.json`.
