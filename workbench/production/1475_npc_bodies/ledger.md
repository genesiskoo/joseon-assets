# #1475 NPC 새 몸 넷 — 3D 장부 (modeling_bible §6)

**바이블 칸** = 인물 사람형 NPC(§2 · §4) · **서비스** = Tripo 웹(D-134) · **면 수 상한** = Polycount 12,000 · Triangle · 텍스처 4K 생성 → 반입 1,024 · **예산** = 60 × 4 = **240크레딧 — PD 승인 2026-12-03 「전부 추천대로」**(#1472 중간 묶음 · 다시 뽑기는 따로 여쭘). 사양 = 게임 저장소 `docs/design/npc_variety_2026-12-03.md` §3 · §4.

키: 노파 1.48m · 선비 1.72m · 안주인 1.60m · 나무꾼 1.68m(도호 1.7 기준) · 리깅 = Humanoid Mixamo 65뼈.

## 원화 (Codex CLI gpt-5.6-sol · 정면 A포즈 · 빈손 · 참조 = 아낙/장정 A포즈 + H1 보드)

| 날짜 | 몸 | 파일 | 회차 | 자체 검수 | PD 판정 |
|---|---|---|---|---|---|
| 12-03 | 노파 `town_old_f` | `town_old_f/town_old_f_apose.png` | 1 | ○ A포즈 · 빈손 · 손가락 분리 · 머릿수건 · 치마 발목 위 | 대기 |
| 12-03 | 선비 `town_scholar` | `town_scholar/town_scholar_apose.png` | 1 | ○ 큰 챙 갓(불투명) · 도포 정강이 · 소매 손목 · 손 보임 | 대기 |
| 12-03 | 안주인 A `town_madam` | `town_madam_a/town_madam_a_apose.png` | 1 | ○ 쪽 + 비녀 · 풍성한 치마 · 저고리 색이 옥색보다 쑥색 쪽 | 대기 (A/B 중 하나) |
| 12-03 | 안주인 B `town_madam` | `town_madam_b/town_madam_b_apose.png` | 1 | △ 장옷 쓴 윤곽은 뚜렷 · 장옷 자락·빈 소매가 팔 뒤에 붙어 리깅 위험 | 대기 (A/B 중 하나) |
| 12-03 | 나무꾼/약초꾼 `town_woodman` | `town_woodman/town_woodman_apose.png` | 1 | ○ 삿갓형 패랭이 · 배자 · 걷은 소매 · 행전 · 손 보임 | 대기 |

Codex 주간 창: 생성 전 3% → 생성 뒤 3%(남음 97% · 리셋 12-10).

## 3D (PD 원화 고름 뒤)

| 물건 | 게임 id | 입력 그림 | 서비스 | 작업 id | 설정 | 결과 면 수 | 텍스처 | 판정 | 차감 | 잔액(전 → 후) |
|---|---|---|---|---|---|---|---|---|---|---|
