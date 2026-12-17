
## #1509 클래스 몸소리

생성 = ElevenLabs Sound Effects v2 직접 API (`joseon/tools/sfx_gen.py`, 키 `joseon/.env`), 출력 pcm_44100. 구독 크레딧 1524.
`<큐>_vN.wav` = 손질본(끝 딸깍 자름 · 25 Hz 고역 통과, 32-bit float) · 날것 = `<큐>/_raw/` (design/audio.md §4.5.1, #399). 길이·LUFS·피크 = 손질본.

| 큐 | 변주 | 길이 | LUFS | 피크 | 손질·흠 | request | 프롬프트 요지 |
|---|---|---|---|---|---|---|---|
| cheongyeon_kiai | v1 | 0.59s | -10.5 | 0.0 | 끝 −9 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % · **CLIP 10** | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v2 | 0.57s | -14.0 | -4.3 | 끝 −26 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v3 | 0.59s | -10.7 | -0.8 | 끝 −8 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v4 | 0.58s | -15.1 | -0.8 | 끝 −20 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v5 | 0.58s | -9.3 | 0.2 | 끝 −20 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 17** | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v6 | 0.59s | -15.8 | -2.2 | 끝 −14 ms · 25 Hz(+0.2 LU) · 20 Hz 아래 0.6 → 0.1 % | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v7 | 0.57s | -14.8 | 0.1 | 끝 −34 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 10 → 0.2 % · **CLIP 21** | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_kiai | v8 | 0.58s | -12.7 | -1.5 | 끝 −17 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean shaman woman's short firm exertion as she swings a ritual blade, one clear … |
| cheongyeon_hurt | v1 | 0.77s | -14.4 | 0.2 | 끝 −27 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 24** | - | Single short female pain sound after taking a hit, a quick sharp inhale and a restrained l… |
| cheongyeon_hurt | v2 | 0.77s | -11.9 | 0.2 | 끝 −27 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 1** | - | Single short female pain sound after taking a hit, a quick sharp inhale and a restrained l… |
| cheongyeon_hurt | v3 | 0.77s | -6.2 | 0.2 | 끝 −27 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 61** | - | Single short female pain sound after taking a hit, a quick sharp inhale and a restrained l… |
| cheongyeon_hurt | v4 | 0.79s | -8.7 | 0.3 | 끝 −9 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 81** | - | Single short female pain sound after taking a hit, a quick sharp inhale and a restrained l… |
| cheongyeon_hurt | v5 | 0.79s | -8.1 | 0.1 | 끝 −12 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % · **CLIP 14** | - | Single short female pain sound after taking a hit, a quick sharp inhale and a restrained l… |
| cheongyeon_hurt | v6 | 0.79s | -11.2 | 0.1 | 끝 −7 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % · **CLIP 4** | - | Single short female pain sound after taking a hit, a quick sharp inhale and a restrained l… |
| cheongyeon_die | v1 | 1.75s | -17.3 | -3.2 | 끝 −11 ms · 25 Hz(-0.2 LU) · 20 Hz 아래 0 → 0 % | - | Female death breath, a woman in her early twenties with a clear calm voice, one soft broke… |
| cheongyeon_die | v2 | 1.75s | -19.5 | -5.1 | 끝 −12 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % | - | Female death breath, a woman in her early twenties with a clear calm voice, one soft broke… |
| cheongyeon_die | v3 | 1.75s | -18.1 | -5.8 | 끝 −8 ms · 25 Hz(-0.3 LU) · 20 Hz 아래 0 → 0 % | - | Female death breath, a woman in her early twenties with a clear calm voice, one soft broke… |
| cheongyeon_die | v4 | 1.75s | -23.0 | -13.5 | 끝 −7 ms · 25 Hz(-0.3 LU) · 20 Hz 아래 0 → 0 % | - | Female death breath, a woman in her early twenties with a clear calm voice, one soft broke… |
| cheongyeon_levelup | v1 | 0.99s | -13.8 | -1.0 | 끝 −8 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single calm grateful female breath, a soft clear 'ha' of quiet relief and resolve, a young… |
| cheongyeon_levelup | v2 | 0.99s | -11.1 | 0.4 | 끝 −7 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % · **CLIP 8** | - | Single calm grateful female breath, a soft clear 'ha' of quiet relief and resolve, a young… |
| cheongyeon_levelup | v3 | 0.99s | -15.4 | -2.6 | 끝 −13 ms · 25 Hz(-0.2 LU) · 20 Hz 아래 0 → 0 % | - | Single calm grateful female breath, a soft clear 'ha' of quiet relief and resolve, a young… |
| cheongyeon_levelup | v4 | 0.99s | -8.0 | 0.4 | 끝 −12 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % · **CLIP 193** | - | Single calm grateful female breath, a soft clear 'ha' of quiet relief and resolve, a young… |
| cheongyeon_levelup | v5 | 0.99s | -15.0 | -3.4 | 끝 −8 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single calm grateful female breath, a soft clear 'ha' of quiet relief and resolve, a young… |
| doho_kiai | v1 | 0.42s | -14.8 | -1.0 | 끝 −62 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0.3 → 0 % | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v2 | 0.45s | -9.7 | 0.7 | 끝 −28 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 115** | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v3 | 0.48s | -15.8 | -3.9 | 끝 −5 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v4 | 0.47s | -15.8 | -1.5 | 끝 −11 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v5 | 0.47s | -9.5 | 0.4 | 끝 −10 ms · 25 Hz(-0.3 LU) · 20 Hz 아래 0.3 → 0 % · **CLIP 290** | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v6 | 0.45s | -8.7 | 0.5 | 끝 −30 ms · 25 Hz(-0.3 LU) · 20 Hz 아래 0.5 → 0 % · **CLIP 371** | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v7 | 0.46s | -10.3 | 0.4 | 끝 −25 ms · 25 Hz(-0.2 LU) · 20 Hz 아래 0 → 0 % · **CLIP 103** | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_kiai | v8 | 0.47s | -15.8 | 0.0 | 끝 −6 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0.1 → 0 % · **CLIP 2** | - | A Korean swordsman in his thirties, single short relaxed exertion as he slashes, one low c… |
| doho_hurt | v1 | 0.78s | -20.9 | -2.4 | 끝 −22 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single short male pain grunt after taking a hit, a man in his thirties with a low relaxed … |
| doho_hurt | v2 | 0.79s | -13.2 | 0.2 | 끝 −11 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 11** | - | Single short male pain grunt after taking a hit, a man in his thirties with a low relaxed … |
| doho_hurt | v3 | 0.79s | -11.5 | -0.4 | 끝 −8 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single short male pain grunt after taking a hit, a man in his thirties with a low relaxed … |
| doho_hurt | v4 | 0.79s | -25.1 | -9.2 | 끝 −8 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single short male pain grunt after taking a hit, a man in his thirties with a low relaxed … |
| doho_hurt | v5 | 0.79s | -24.9 | -2.7 | 끝 −12 ms · 25 Hz(+0.2 LU) · 20 Hz 아래 0 → 0 % | - | Single short male pain grunt after taking a hit, a man in his thirties with a low relaxed … |
| doho_hurt | v6 | 0.79s | -11.4 | 0.2 | 끝 −9 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 7** | - | Single short male pain grunt after taking a hit, a man in his thirties with a low relaxed … |
| gwisae_kiai | v1 | 0.46s | -13.9 | -4.8 | 끝 −24 ms · 25 Hz(-0.0 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean woman assassin's single short sharp exertion as she slashes with a dagger, … |
| gwisae_kiai | v2 | 0.45s | -12.4 | -2.8 | 끝 −30 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean woman assassin's single short sharp exertion as she slashes with a dagger, … |
| gwisae_kiai | v3 | 0.47s | -14.2 | -1.6 | 끝 −10 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean woman assassin's single short sharp exertion as she slashes with a dagger, … |
| gwisae_kiai | v4 | 0.47s | -9.8 | 0.2 | 끝 −14 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 32** | - | A young Korean woman assassin's single short sharp exertion as she slashes with a dagger, … |
| gwisae_kiai | v5 | 0.47s | -14.4 | -1.6 | 끝 −15 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean woman assassin's single short sharp exertion as she slashes with a dagger, … |
| gwisae_kiai | v6 | 0.47s | -15.2 | -4.1 | 끝 −10 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % | - | A young Korean woman assassin's single short sharp exertion as she slashes with a dagger, … |
| gwisae_hurt | v1 | 0.79s | -18.6 | -3.1 | 끝 −12 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single short female pain grunt after taking a hit, sharp inward gasp then a low stifled gr… |
| gwisae_hurt | v2 | 0.77s | -16.5 | -0.6 | 끝 −32 ms · 25 Hz(-0.0 LU) · 20 Hz 아래 0 → 0 % | - | Single short female pain grunt after taking a hit, sharp inward gasp then a low stifled gr… |
| gwisae_hurt | v3 | 0.79s | -9.8 | -1.1 | 끝 −7 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % | - | Single short female pain grunt after taking a hit, sharp inward gasp then a low stifled gr… |
| gwisae_hurt | v4 | 0.79s | -8.8 | 0.2 | 끝 −7 ms · 25 Hz(-0.1 LU) · 20 Hz 아래 0 → 0 % · **CLIP 61** | - | Single short female pain grunt after taking a hit, sharp inward gasp then a low stifled gr… |
| gwisae_hurt | v5 | 0.79s | -12.6 | -0.0 | 끝 −7 ms · 25 Hz(+0.0 LU) · 20 Hz 아래 0 → 0 % · **CLIP 2** | - | Single short female pain grunt after taking a hit, sharp inward gasp then a low stifled gr… |
| gwisae_hurt | v6 | 0.79s | -18.3 | -7.3 | 끝 −8 ms · 25 Hz(+0.1 LU) · 20 Hz 아래 0 → 0 % | - | Single short female pain grunt after taking a hit, sharp inward gasp then a low stifled gr… |
