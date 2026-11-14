# #1050 1막 연출 — 소리꾼 녹음 + 종이·붓 효과음

게임 반입 = `assets/audio/bgm/act1_opening.ogg`(172.25초 · −18 LUFS) · `assets/audio/sfx/ui/act1_ink_bleed_1` · `act1_ink_drop_1` · `act1_brush_touch_1`. 시각표 = 게임 저장소 `docs/design/act1_opening_2026-10-31.md` §5.2.1.

## PD 판정 (2026-11-14)
- 소리꾼 = Suno v6 **B1** (`c72b8d99`) — 받아쓰기 대조로 약조 대사 두 줄 · 끝 「어슬렁어슬렁」이 빠진 걸 찾아 **구간 교체**: 약조 대사 = **A v1** (`ea327041`) · 끝 = **B v1** (`d998de74`).
- 효과음 = 먹 번짐 **v2** · 먹물 **v3** · 붓 **v2** (`sfx/` — ElevenLabs SFX v2, `sfx_batch.json`).
- 귀새 마디 6 = **소리꾼 없음** (「소리꾼 빼고 합치자」) — 시도 4판(남 `57942b62`·`167d4c88` · 여 `bc829095`·`9235102c`)은 쓰지 않음.

## 파일
- `suno.json` · `suno_prompt.md` — 본편 4곡 주소·설정·프롬프트 · `*_aligned.json` — Suno 가사 정렬(원곡 가사 기준이라 교체본엔 못 씀)
- `suno_fix/*.mp3` — Suno 내려받기 원본(B1 전체 · 교체본 8개)
- `scripts/splice.py` — B1 + A v1 + B v1 이어 붙이기(숨 자리 60 ms 등전력 겹침 · 짝 = 「그 틈으로」 첫소리 / 「웬 도사라」 뒤 북) · `splice_guisae.py`(쓰지 않은 귀새판) · `xcorr.py` `words.py` `asr.py` = 짝 찾기·받아쓰기(faster-whisper medium — 판소리엔 약함)
- `index.html` — 효과음 후보 청취판

## git 밖 (다시 만들 수 있음)
- `suno_fix/B1_fixed.wav` 33,072,044 B · sha256 `3e89667bac7c676fecfc890aa7d6523f7826aed9bfe190d9f23ffc53f6adcac4` — mp3를 wav로 푼 뒤 `scripts/splice.py`로 다시 만든다(경로는 대본 머리에서 고침)
- `suno_fix/B1_guisae*.wav` · `*_preview.mp3` · `*_tail.mp3` · `1050_*_listen.html` — 판정용 사본
