# 대화 초상 BCA 파이프라인 대본 (#1327 달래 · #1328 갑돌 · #1329 억쇠)

도깨비(#1326) 때 세션 임시 폴더에만 있던 대본을 여기로 옮겼다. 규칙·사연은 게임 저장소 `assets/portraits/idle/README.md`.

| 순서 | 무엇 | 명령 |
|---|---|---|
| 1 | 키아트 2:3 → 9:16 1520×2688 (인물 높이 0.05~0.95 · 발 0.95 · 틀 자동 측정) | `python fit916.py <키아트.png> <id>_916.png` |
| 2 | 숨 쉬는 루프 (Comfy Cloud · 유료) | `C:\ComfyUI\.venv\Scripts\python.exe C:\ComfyUI\user\default\scripts\loop_bca.py --backend cloud --src <id>_916.png --tag jo_<id>_t1_ --len 81 --blen 81` |
| 3 | 이음 · 리타임 | `…\joseon_portrait_post.py --chars <id>_t1 --skip-sheet` |
| 4 | 선명도(SeedVR2 · 유료) + 배경 지우기 시트 (CPU 한 사람 ≈ 30분) | `…\python.exe svr_batch.py <작업 폴더> <시트 폴더> dallae_t1,gapdol_t1,eoksoe_t1` |
| 5 | 얼굴 자르기 값 | `python bust.py <시트 폴더>\<id>_t1_idle_frame0_alpha.png` |
| 6 | 눈으로 볼 띠 그림 | `python strip.py <루프.webp> strip.jpg 8` |

맞춘 원화 = `1327_dallae_bca/dallae_C_916.png` · `1328_gapdol_bca/gapdol_B_916.png` · `1329_eoksoe_bca/eoksoe_B_916.png` (2026-12-04).

| 7 | 시트 `.import` 맞춤 (svr_batch는 안 쓴다) | 시트·메타·frame0를 게임 `assets/portraits/idle/`에 복사 → `godot --headless --import` → `python fix_import.py <시트>.webp.import …` → `--headless --import` 한 번 더 |

**2026-12-05 끝**: 세 사람 모두 1~7단계 완료(게임 가지 `claude/1327-npc-bca`). 실측 — 이음 달래 1.08/0.77(M50) · 갑돌 0.92/0.88(M42) · 억쇠 1.01/0.43(M10) · SeedVR2 클라우드 한 사람 ≈ 3분 · 배경 지우기 CPU 한 사람 60~67분(단위 시험과 같이 돌 때 — 혼자면 ≈ 30분).
- 12-04에는 2단계에서 Comfy Cloud가 `402 subscription_inactive`(구독 꺼짐)로 거절 → PD가 월 구독을 켠 뒤 이어 함. 구독 없이 충전 크레딧만으로는 Cloud 워크플로가 안 돈다. 로컬 ComfyUI에는 fp8 Wan · SeedVR2 모델이 없다(q4 gguf만 — 브릿지 떨림으로 반증된 길).
- 4단계 내려받기가 `RemoteDisconnected`로 끊길 수 있다 — 같은 명령을 다시 돌리면 `jobs.json`·`.done`으로 이어 한다(클라우드 재실행 없음).

## 갑돌 다시 (2026-12-05 · PD 「갑돌 새로만들어 애가 맛이 가보인데」)

1차 `gapdol_t1`(키아트 B — 위를 보는 멍한 눈, 루프에서 눈이 감김)을 걷고 키아트 H로 다시 만들었다. 게임 시트 = `gapdol_t2`.

- 키아트 2차 D~H(`1328_gapdol_bca/`) — 얼굴 지시를 「또렷이 뜬 눈 · 보는 사람 응시 · 멍함·졸림 금지」로 바꿈. 비교판 `compare_gapdol_r2.jpg`.
- **루프는 기본값으로 안 된다**: 81프레임 · 시드 77777에서는 손을 띠·비녀에 둔 자세(D · E)는 팔이 흘러내리고, 팔을 내린 자세(G · H)도 패랭이를 고쳐 쓰거나 몸을 돌렸다(cfg 1.0이라 금지 프롬프트가 거의 안 먹는다).
- 통한 조합 = **`loop_eyes.py 12345 gapdol_H_916.png t11 49`** — 길이 49 · 시드 12345 · 「눈을 뜬 채 보는 사람을 본다」 지시문(POS_S · POS_C · NEG 덮어쓰기). 지시문 없이 길이만 줄인 판(t10)은 팔은 가만하지만 눈이 반쯤 감긴 구간이 길었다 — 시트까지 만들고 버렸다.
- **선명도 단계 전에 `face_strip.py <루프.webp> face.jpg`로 얼굴만 크게 뽑아 눈을 본다.** 띠 사진(전신 8장)으로는 눈 감김이 안 보인다. 시트 한 벌 = CPU 1시간이라 여기서 거르는 게 싸다.
- 실측: 이음 1.08 / 0.95(M42) · rest 56 · 루프 12벌(t2~t13) 가운데 1벌 채택 · 배경 지우기 CPU 67~72분(한 번은 메모리 부족으로 떨어져 자동 재시도).
