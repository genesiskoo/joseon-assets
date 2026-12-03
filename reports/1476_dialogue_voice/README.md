# #1476 대사 음성 빈 줄 채우기 1차 (ElevenLabs v4, 2026-12-03)

정적 대사 693줄 가운데 캐스팅이 있는 화자의 빈 줄 214개를 채웠다 — 새 녹음 187 · 글이 고쳐져 다시 녹음한 줄 27. 화자 = 무당 할매 66 · 주모 53 · 도호 34 · 촌장 28 · 김 영감 12 · 구미호 12 · 도깨비 5 · 억쇠 4. 캐스팅이 없는 화자(귀새 · 달래 · 갑돌 · 마을 사람) 302줄은 #994 몫.

- `raw/` = ElevenLabs 원본 mp3 214개(파일 이름에 요청 SHA) · `receipts/` = 줄마다 요청·응답 영수증 · `plans/` = 고정 계획 · `sources/` = 대본 출처
- `manifest.json` · `intake.json` · `intake_records/` · `qa.json` = 반입(-18 LUFS · TP ≤ -1.5 · PCM16 모노 44.1k)과 실측 검사 · `credit_ledger/` · `preflight.json` = 크레딧 기록
- `stt.json` = 받아쓰기 대조(대본 글 ↔ 녹음) · `generate.log` · `intake.log` · `logs/` = 생성·반입 실행 로그
- `listen_page/` = PD 청취판 틀(`template.html`)과 줄 목록(`rows.json`) — 판 = https://claude.ai/artifact/3StzHPikK2VffVEUC6oLse

크레딧: 5,787자 · 977. 도호 34줄 = 연기 판(안정 0.0 + 태그 · PD 11-05 #825 판정). 게임용 WAV(82MB)는 게임 저장소 `assets/audio/voice/`에만 둔다 — 장부 `docs/design/audio_1476_result.json`의 SHA로 대조.
PD 지시(12-03) = 「음성이 비어있는 부분 생성해서 채워넣자」 → 「일단 다 합치고」.
