# #1475 NPC 새 몸 넷 — 3D 장부 (modeling_bible §6)

**바이블 칸** = 인물 사람형 NPC(§2 · §4) · **서비스** = Tripo 웹(D-134) · **면 수 상한** = Polycount 12,000 · Triangle · 텍스처 4K 생성 → 반입 1,024 · **예산** = 70 × 4 = **280크레딧 — PD 승인 2026-12-03 「추천대로 진행」**(처음 승인 240 = 2K 값 → 4K 280으로 다시 승인 · 면 수 칸 최솟값 20,000이라 20,000으로 뽑고 반입 때 `decimate_glb.py --tris=12000`). 사양 = 게임 저장소 `docs/design/npc_variety_2026-12-03.md` §3 · §4.

키: 노파 1.48m · 선비 1.72m · 안주인 1.60m · 나무꾼 1.68m(도호 1.7 기준) · 리깅 = Humanoid Mixamo 65뼈.

## 원화 (Codex CLI gpt-5.6-sol · 정면 A포즈 · 빈손 · 참조 = 아낙/장정 A포즈 + H1 보드)

| 날짜 | 몸 | 파일 | 회차 | 자체 검수 | PD 판정 |
|---|---|---|---|---|---|
| 12-03 | 노파 `town_old_f` | `town_old_f/town_old_f_apose.png` | 1 | ○ A포즈 · 빈손 · 손가락 분리 · 머릿수건 · 치마 발목 위 | **채택**(PD 12-03) |
| 12-03 | 선비 `town_scholar` | `town_scholar/town_scholar_apose.png` | 1 | ○ 큰 챙 갓(불투명) · 도포 정강이 · 소매 손목 · 손 보임 | **채택** |
| 12-03 | 안주인 A `town_madam` | `town_madam_a/town_madam_a_apose.png` | 1 | ○ 쪽 + 비녀 · 풍성한 치마 · 저고리 색이 옥색보다 쑥색 쪽 | **채택**(PD 「안주인 A로 진행」) |
| 12-03 | 안주인 B `town_madam` | `town_madam_b/town_madam_b_apose.png` | 1 | △ 장옷 쓴 윤곽은 뚜렷 · 장옷 자락·빈 소매가 팔 뒤에 붙어 리깅 위험 | 버림(A 채택) |
| 12-03 | 나무꾼/약초꾼 `town_woodman` | `town_woodman/town_woodman_apose.png` | 1 | ○ 삿갓형 패랭이 · 배자 · 걷은 소매 · 행전 · 손 보임 | **채택** |

Codex 주간 창: 생성 전 3% → 생성 뒤 3%(남음 97% · 리셋 12-10).

## 3D (12-03 · ego 브라우저 · 설정 = H3.1 · 한 장 입력 · Ultra 켬 · Part completion 끔 · Texture 4K · Remove Lighting 켬 · PBR 끔 · Triangle · Polycount 20,000(최솟값) · Private · Parts · 8K 끔)

| 물건 | 게임 id | 입력 그림 | 서비스 | 작업 id | 설정 | 결과 면 수 | 텍스처 | 판정 | 차감 | 잔액(전 → 후) |
|---|---|---|---|---|---|---|---|---|---|---|
| 선비 몸 | `town_scholar` | `town_scholar/town_scholar_apose.png` | Tripo 웹 HD · 한 장 | `8108a752-5cd8-4d95-8f38-a6217c4bbb49` | 위 | Triangle 19,450 · 정점 12,470 | 4K → 반입 1,024 | 채택(앞·옆·뒤 통과 — 갓 · 도포 · 손 분리) | 50 | 23,205 → 23,155 |
| 노파 몸 | `town_old_f` | `town_old_f/town_old_f_apose.png` | 〃 | `9b371ac6-43fa-47d0-8ca2-b4ccb177136e` | 위 | Triangle 18,816 · 정점 12,935 | 〃 | 채택(머릿수건 · 쪽 · 짚신) | 50 | → 23,105 |
| 안주인 몸 | `town_madam` | `town_madam_a/town_madam_a_apose.png` | 〃 | `61a65087-2e65-4e74-b2cc-5a308ad95068` | 위 | Triangle 18,962 · 정점 12,614 | 〃 | 채택(쪽 · 긴 비녀 · 풍성한 치마) | 50 | → 23,055 |
| 나무꾼 몸 | `town_woodman` | `town_woodman/town_woodman_apose.png` | 〃 | `3e1645b2-ffdc-4501-9e7f-ea9aa19800e7` | 위 | Triangle 19,827 · 정점 12,475 | 〃 | 채택(패랭이 · 배자 · 행전) | 50 | → 23,005 |
| 리깅 ×4 | 위 넷 | — | Rig · Humanoid · Mixamo(Auto Rig) | 각 같은 작업 id | — | 65뼈 `mixamorig:*` | — | 채택 | 20 × 4 | 23,005 → **22,925** |

**합계 280크레딧**(승인 그대로) · 다시 뽑기 0 · 내보내기 0.

## 동작 · 내보내기 (무료)

프리셋 5(idle · walk · sit · standing_relax · dig) → Export GLB · 4k · 뼈대 켬 · 동작 5 · stay in place. 검수 렌더(Blender 평면 · 앞·옆·뒤) = `review/<id>_turn.jpg`.

| 파일 | SHA-256 | 비고 |
|---|---|---|
| `town_scholar/tripo_web_1475/town_scholar_tripo_anim5.glb` | `f00a3b74b228ede6d75142b66cad7651da27cc7b6902fdf3f04e9a16a3e077aa` | 리깅 + 동작 5 |
| `town_old_f/tripo_web_1475/town_old_f_tripo_anim5.glb` | `af4c272ec23f944bb54743c15c7b8b00e3155aca3bdf5cb7c6dde3e59b482742` | 〃 |
| `town_madam_a/tripo_web_1475/town_madam_tripo_anim5.glb` | `3a87fd40948ebd2458f8e291c067488cf22373884073716d6cbb0990101d9d8c` | 〃 |
| `town_woodman/tripo_web_1475/town_woodman_tripo_anim5.glb` | `af268cb6882c3abf4bf326d8059ef975c8d823cca5567cb7507596e9dd5bfb59` | 〃 |
| `<id>/tripo_web_1475/<id>_tripo_mesh.glb` ×4 | (리깅 전 · 검수용) | 선비 `7d65dfd8…` · 노파 `16bb415f…` · 안주인 `18d4582e…` · 나무꾼 `b0342748…` |

메모: 화면을 열 때마다 AI Model이 H3.5 Preview(65)로 돌아와 매번 H3.1로 골랐다 · 조명 지우기는 소품 값(끔)으로 남아 있어 켬으로 바꿨다(다음 소품 생성 전에 다시 끔으로) · Triangle 면 수 칸 최솟값 20,000(12,000 입력 안 됨). 반입(decimate → albedo_ops → intake_model)은 게임 저장소 #1475 자리에서.

## 안주인 비녀 고침 (2026-12-04 · 0크레딧 · Blender)

- **결함**: Tripo가 비녀를 쪽 뒤로 뻗은 납작한 주걱 두 장(V자 · 따로 떨어진 은색 섬 6 · 정점 276 · 면 414)으로 만들었다 — 앞·옆 렌더에선 날이 서 가는 선으로만 보이고, 게임 각도(위에서 내려봄)에선 대기 자세부터 토끼 귀로 보인다. 리깅은 정상(Head 0.6 / Neck 0.4 · 머리뼈 대비 편차 ≤ 6mm).
- **고침** `town_madam_a/fix_pin.py`: 주걱 섬 지움 → 쪽 가운데 매듭에 남은 뾰족한 뿌리(정점 43)를 매듭 안으로 눌러 넣고 은색 면 21개를 머리털 색 자리로 → 쪽을 가로지르는 가는 막대(8각 · 길이 0.132 · 반지름 0.004→0.0055) + 한쪽 머리 구슬(반지름 0.0105). 은색 = 주걱 텍스처에서 가장 고른 자리(uv 0.7144, 0.0505) · 무게 = 쪽 머리털과 같은 값. 메시만 갈아 끼움(`decimate_swap.swap`) — 클립 5 · 트랙 195 · 관절 65 · 그림 바이트 그대로(`compare` SAME). 삼각형 18,962 → 18,660.
- **결과** `town_madam_a/tripo_web_1475/town_madam_tripo_anim5_pinfix.glb` · sha256 `96b603747e275abbfa0654659bdc6ea429f93b0c57c5e32e0b9dc4b53af45be8` — 반입은 이 파일로(18,660 → 12,000 · shrink 1024 · sharpen · matte).
- 다시 돌리기: `blender --background --factory-startup --python town_madam_a/fix_pin.py -- <anim5.glb> <결과.glb> <joseon/tools/blender> [막대 y=0.045] [z=0.876]`
