# #1365 HUD 창 단추 그림 — 의뢰 · 지도

- 날짜: 2026-11-16 · 카드: joseon-hunters #1365 (HUD·술법 고르기 UX) · 게임 착륙 407f3b370
- 쓰임: HUD 받침 위 창 단추 여섯 중 의뢰(Q) · 지도(Tab) 단추 그림 — `assets/sprites/ui/hud_v2/quest.png` · `map.png` (128×128)
- 제작: Codex CLI 내장 image_gen (`codex exec -m gpt-5.6-sol`, 저장소 밖 빈 폴더) · 화풍 참조 = hud_v2/character · inventory · skills.png
- 프롬프트 요지: 조선 다크 판타지 · 손으로 칠한 사실적 소품 한 개 · 3/4 시점 · 투명 배경 · 낡은 한지 · 먹 · 주홍 한 점. ① 반쯤 펼친 두루마리(먹 글줄 · 낙관 · 가죽 끈) ② 접었다 편 지도(먹 산줄기 · 길 · 주홍 점)
- 처리(`process.py`): 알파 가장자리 2px 깎기(5×5 최소 + 0.8 흐림 — 크로마 찌꺼기) → 알파 24 경계 자르기 → 정사각 여백 → LANCZOS 128. 다시 칠하지 않음.
- 원본 SHA-256: quest_raw 4506538df04b986a58551fd0f9c16a19f43c9a16963097d3f896d7309f53574d · map_raw 4b411ed32613cda66bd9f92af904e19efd6aaefe3f1b5de18f31d5384a965081
- 판정: PD 11-16 전/후 사진 「합쳐」(그림 따로 언급 없음 — 1판 그대로 반입). 다시 뽑으면 이 폴더에 r2로.
- 비용: Codex 주간 창 2% 사용 뒤 남음 98% (생성 1회 · 52,723 토큰)
