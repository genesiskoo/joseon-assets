"""시안 7 = 시안 6 구성 + ① 카메라 다시(PD 11-27 「줌이 아무 데나 리니어하게 천천히 — 엣지 있게」) ② 전투 몰아치기(PD 「평타 위주면 밋밋 — 스타일리시하게」).
- 카메라: 줌은 피사체(도호 · 말하는 사람 얼굴 · 보스 · 전리품)를 붙들고, 박에 맞춰 탁 꽂히거나(out5) 툭 끊어 당긴다(step). 천천히 미는 줌은 없앰.
  타격 순간(게임 소리에서 찾음)에 흔들림 + 색 갈라짐. 질주 컷은 끝에서 빨려 들어가고 다음 컷이 튀어나오며 시작(줌 넘김).
  (시안 5 · 6의 줌은 편집 도구 셈 오류로 왼쪽 위로 쏠렸다 — trailer.py camera()에서 고침.)
- 전투: raw8 = 술법 연타 촬영(_trailer_capture --capture-only=combo · 평타 없음). 술법 하나 = 한 박(0.43초) 컷으로 몰아친다.
"""
import json, re, sys
SC = "<scratchpad>/"
sys.path.insert(0, SC)
from hits import hits
S = SC + "trailer/"
V = "C:/workspace/joseon/assets/audio/voice/"
R = {k: {"avi": S + k + "/capture_master.avi", "log": S + k + "/capture_raw.log"} for k in ("raw4", "raw5", "raw6", "raw7", "raw8")}
P, PH = 0.4296, 0.39
def beat(k): return PH + P * k

MK = {}
def begin(raw, clip):
    if raw not in MK:
        MK[raw] = {}
        for line in open(R[raw]["log"], encoding="utf-8", errors="replace"):
            m = re.match(r"CAPTURE (\S+) BEGIN (\d+)", line.strip())
            if m:
                MK[raw][m.group(1)] = int(m.group(2))
    return MK[raw][clip]

AT = [0.5, 0.44]          # 도호(화면 한가운데 살짝 위) — 게임 카메라가 도호를 따라간다
r3 = lambda x: round(x, 3)

# ── 카메라 틀 (d = 컷 길이 초, hs = 컷 안 타격 시각들) ────────────────────────────
def shakes(hs, amp, dur=0.24, n=3, t_min=0.0, fallback=None):
    if not [h for h in hs if h >= t_min] and fallback is not None:
        hs = [fallback]
    return [[r3(h), amp, dur] for h in hs if h >= t_min][:n]

def punch_in(d, hs, at=AT, z0=1.0, z1=1.24, amp=12):      # 탁 꽂힘
    return {"z": [[0, z0], [0.13, z1, "out5"], [r3(d), z1 + 0.03]], "at": at, "shake": shakes(hs, amp, fallback=0.1), "aberr": [[0, 0.07, 4]]}

def punch_out(d, hs, at=AT, z0=1.34, z1=1.07, amp=12):     # 당겨 잡았다 탁 빠짐
    return {"z": [[0, z0], [0.15, z1, "out5"], [r3(d), z1 + 0.02]], "at": at, "shake": shakes(hs, amp, fallback=0.1), "aberr": [[0, 0.07, 4]]}

def slam(d, hs, at=AT, z0=1.5, amp=26):                    # 큰 착지 — 넘쳤다 돌아오는 당김 + 큰 흔들림
    return {"z": [[0, z0], [0.22, 1.0, "back"], [r3(d), 1.04]], "at": at, "shake": [[0.0, amp, 0.45]] + shakes(hs, 12, t_min=0.5),
            "mblur": [[0, 0.1, 6]], "aberr": [[0, 0.12, 6]]}

def warp(d, at=AT):                                        # 질주 — 튀어나오며 시작 · 끝에서 빨려 들어감(다음 컷과 이어짐)
    return {"z": [[0, 1.5], [0.22, 1.1, "out5"], [r3(d - 0.14), 1.13], [r3(d), 1.6, "in5"]], "at": at,
            "mblur": [[0, 0.1, 7], [r3(d - 0.08), r3(d), 9]], "whip": [[r3(d - 0.06), r3(d), 24]]}

def steps(d, at, ts, zs, amp=10):                          # 박마다 툭 끊어 당김(점프 컷 줌) — ts = 끊는 시각들, zs = 배율들(처음 + 끊을 때마다)
    z = [[0, zs[0]]]
    for t, zz in zip(ts, zs[1:]):
        z += [[r3(t), z[-1][1]], [r3(t + 0.001), zz, "step"]]
    z.append([r3(d), z[-1][1] + 0.02])
    return {"z": z, "at": at, "shake": [[r3(t), amp, 0.2] for t in ts], "ss": 2}

def talk(d, at, t_punch=None, z=(1.0, 1.1, 1.27)):         # 대화 — 탁 자리 잡고, 힘 줄 말에서 얼굴로 툭
    k = [[0, z[0]], [0.5, z[1], "out5"]]
    if t_punch:
        k += [[r3(t_punch), z[1] + 0.012], [r3(t_punch + 0.001), z[2], "step"]]
    k.append([r3(d), k[-1][1] + 0.015])
    return {"z": k, "at": at, "ss": 2}

NPC_R = [0.72, 0.8]       # 띠 오른쪽 초상 + 글자가 같이 잡히는 점
DOHO_L = [0.3, 0.8]

RUN = dict(speed=1.5, blur=3, vignette=0.55, flash=[0.12, 0.28], cam=warp)
TK = dict(gain_db=8, vignette=0.5)
G = {"town": 1.25, "jeong": 1.4, "gureum": 1.15, "autumn": 1.3, "cave": 1.45}
FL = [0.12, 0.3]

BLITZ = json.load(open(SC + "blitz7.json", encoding="utf-8"))   # [[raw, clip, from, 박 수, 감마, 틀("in"|"out"|"slam"), speed]…] — 촬영본을 보고 고른 술법 컷

cuts = [
    # 0 — 찬 회오리: 당겨 잡았다가 터질 때 탁 빠짐
    ("raw4", "10_cold_whirl", 36, 4, 1.2, 1.05, dict(cam=lambda d, hs: {"z": [[0, 1.45], [r3(hs[0] if hs else 0.5), 1.5], [r3((hs[0] if hs else 0.5) + 0.18), 1.0, "out5"], [r3(d), 1.05]],
                                                                         "at": AT, "shake": shakes(hs, 18, 0.3), "aberr": [[r3(hs[0] if hs else 0.5), 0.1, 5]]})),
    # 질주 1 (보이스오버: 할매 「봉인이 흔들리오」)
    ("raw6", "50_run_town", 150, 7, G["town"], 1.05, RUN),
    ("raw6", "53_run_jeong", 282, 10, G["jeong"], 1.08, RUN),
    ("raw6", "55_run_cave", 0, 13, G["cave"], 1.05, RUN),
    # 대화 — 무당 할매(「구미호」에서 얼굴로) · 촌장(「더는 잃을 수 없소」에서)
    ("raw7", "23_talk_shaman", 342, 25, 1.3, 1.05, {**TK, "cam": lambda d, hs: talk(d, NPC_R, 2.75)}),
    ("raw7", "24_talk_elder", 50, 35, 1.3, 1.05, {**TK, "cam": lambda d, hs: talk(d, NPC_R, 2.55, (1.16, 1.08, 1.27))}),
    # 드롭 — 도약(느리게 · 빨려 들어감) → 착지
    ("raw6", "16_leap_storm", 58, 37, 1.15, 1.05, dict(speed=0.5, interp=True, flash=[0.16, 0.5],
                                                      cam=lambda d, hs: {"z": [[0, 1.0], [r3(d), 1.34, "in"]], "at": AT, "ss": 2})),
    ("raw6", "16_leap_storm", 84, 39, 1.15, 1.05, dict(flash=[0.14, 0.75], cam=lambda d, hs: slam(d, hs))),
]
# 몰아치기 — 술법 하나 = 한두 박
kb = 39
for i, (raw, clip, f, nb, g, frame, sp) in enumerate(BLITZ):
    kb += nb
    fn = {"in": punch_in, "out": punch_out, "slam": slam}[frame]
    cuts.append((raw, clip, f, kb, g, 1.06, dict(speed=sp, flash=[0.08, 0.22] if frame != "slam" else [0.12, 0.6], cam=fn)))
assert kb == 58, kb
cuts += [
    # 흑랑 막타 → 寶
    ("raw5", "30_boss_heukrang", 22, 62, 1.35, 1.05, dict(maxn=206, flash=[0.16, 0.45],
                                                         cam=lambda d, hs: {**punch_out(d, hs, [0.5, 0.42], 1.4, 1.0, 16), "ss": 1})),
    # 전리품 — 떨어진 물건에 탁 → 가방 설명으로 휙
    ("raw5", "40_loot", 130, 68, 1.3, 1.05, dict(cam=lambda d, hs: {"z": [[0, 1.0], [0.2, 1.42, "out5"], [1.15, 1.45], [1.45, 1.3, "io"], [r3(d), 1.32]],
                                                                   "at": [[0, 0.37, 0.3], [1.15, 0.37, 0.3], [1.45, 0.9, 0.22, "io"]], "mblur": [[1.2, 1.4, 5]], "ss": 2})),
    # 대화 — 주모(외상)
    ("raw7", "26_talk_jumo_credit", 50, 74, 1.35, 1.05, {**TK, "cam": lambda d, hs: talk(d, DOHO_L, None, (1.0, 1.12, 1.12))}),
    ("raw7", "26_talk_jumo_credit", 222, 82, 1.35, 1.05, {**TK, "cam": lambda d, hs: talk(d, NPC_R, 1.25, (1.2, 1.1, 1.27))}),
    # 질주 2 — 더 깊이 (보이스오버: 할매 「굴 안에서 누가 이름을 부르거든」)
    ("raw6", "54_run_autumn", 600, 86, G["autumn"], 1.08, RUN),
    ("raw6", "53_run_jeong", 600, 89, G["jeong"], 1.08, RUN),
    ("raw6", "55_run_cave", 725, 92, G["cave"], 1.05, RUN),
    ("raw6", "55_run_cave", 236, 96, G["cave"], 1.05, RUN),
    # 봉밀굴 문 — 도호 「그러니 안에서 끝내야지」 · 사슬이 녹는다(문으로 빨려 들어감)
    ("raw6", "22_seal_gate", 1160, 102, 1.35, 1.05, {**TK, "cam": lambda d, hs: talk(d, DOHO_L, 0.9, (1.0, 1.1, 1.24))}),
    ("raw6", "22_seal_gate", 1676, 105, 1.3, 1.05, dict(cam=lambda d, hs: {"z": [[0, 1.0], [0.2, 1.12, "out5"], [r3(d - 0.3), 1.18], [r3(d), 1.9, "in5"]],
                                                                          "at": [0.52, 0.3], "mblur": [[r3(d - 0.1), r3(d), 9]], "ss": 2})),
    # 보스 셋 — 박마다 툭툭 당김
    ("raw4", "31_boss_jangsanbeom", 0, 111, 1.45, 1.08, dict(flash=[0.16, 0.45], cam=lambda d, hs: steps(d, [0.36, 0.24], [P * 2, P * 4], [1.0, 1.25, 1.55]))),
    ("raw5", "32_boss_bulgasari", 0, 116, 1.3, 1.05, dict(flash=FL, cam=lambda d, hs: steps(d, [0.4, 0.3], [P * 2, P * 4], [1.5, 1.2, 1.0]))),
    ("raw4", "31_boss_jangsanbeom", 1380, 125, 1.45, 1.08, dict(flash=FL, cam=lambda d, hs: {"z": [[0, 1.3], [0.16, 1.08, "out5"], [r3(d), 1.12]], "at": [0.48, 0.4],
                                                                                          "shake": shakes(hs, 16, 0.3, 5), "pulse": [0.03, P, 0.0], "aberr": [[0, 0.08, 5]]})),
    ("raw5", "99_title", 0, None, 1.0, 1.0, {}),
]
out, t = [], 0.0
for raw, clip, f, kend, g, s, extra in cuts:
    sp = extra.get("speed", 1.0)
    tend = 60.0 if kend is None else beat(kend)
    n = min(int(round((tend - t) * 60 * sp)), extra.get("maxn", 10 ** 9))
    d = n / 60 / sp
    c = {"clip": clip, "from": f, "frames": n, **R[raw]}
    c["grade"] = "" if g == 1.0 else f"eq=gamma={g}:saturation={s}"
    hs = [h / 60 / sp for h in hits(R[raw]["avi"], begin(raw, clip) + f, n)] if "cam" in extra else []   # 컷 첫 프레임부터 센 타격 → 컷 안 초
    hs = [h for h in hs if 0.02 <= h <= d - 0.05]
    for k, v in extra.items():
        if k == "maxn":
            continue
        if k == "cam":
            v = v(d, hs) if v is not warp else warp(d)
        c[k] = v
    out.append(c)
    print(f"{t:6.2f} → {t + d:6.2f}  {clip:22s} {raw} from {f} n {n} sp {sp} hits {[round(h, 2) for h in hs]}")
    t += d
print("total", round(t, 3))
vo1, vo2 = 1.6, round(beat(83), 3)
plan = {
    "avi": R["raw6"]["avi"], "log": R["raw6"]["log"], "src_fps": 60, "fps": 60,
    "cuts": out,
    "vo": [
        {"file": V + "NPC_SHAMAN_OFFER_3.wav", "start": vo1, "dur": 5.05, "gain_db": 0},
        {"file": V + "NPC_SHAMAN_AFTER_LAST_BEOM_2.wav", "start": vo2, "dur": 5.2, "gain_db": 0},
    ],
    "game_duck": [[vo1, round(vo1 + 5.1, 2), -7], [vo2, round(vo2 + 5.25, 2), -7]],
    "captions": [
        {"start": 0.3, "dur": 1.45, "ko": "조선 요괴를 베는 핵앤슬래시", "en": "A hack-and-slash through the monsters of Joseon."},
        {"start": vo1 + 0.15, "dur": 4.15, "ko": "봉인이 흔들리오. 요사한 기운이 못골로 새고 있소.", "en": "\"The seal is failing. Something foul is seeping into Motgol.\""},
        {"start": beat(13) + 0.65, "dur": 4.35, "ko": "", "en": "\"A thousand-year-old fox with nine tails — the gumiho stirs.\"", "y": 690},
        {"start": beat(25) + 0.1, "dur": 4.0, "ko": "", "en": "\"The plague took three of our strongest. We can't lose more.\"", "y": 690},
        {"start": beat(39) + 0.05, "dur": 3.3, "ko": "칼, 부적, 그리고 바람을 부르는 도술", "en": "A blade, talismans, and sorcery that calls the storm."},
        {"start": beat(62) + 0.1, "dur": 2.4, "ko": "베고, 줍고, 더 세진다", "en": "Slay. Loot. Grow stronger."},
        {"start": beat(68) + 0.05, "dur": 2.45, "ko": "", "en": "\"Soup's enough. Can I put it on my tab?\"", "y": 690},
        {"start": beat(74) + 0.15, "dur": 3.2, "ko": "", "en": "\"I only run tabs for those who come back alive.\"", "y": 690},
        {"start": vo2 + 0.1, "dur": 5.1, "ko": "굴 안에서 누가 도사 양반 이름을 부르거든, 그건 사람이 아니오.", "en": "\"If something down there calls your name, it isn't human.\""},
        {"start": beat(96) + 0.07, "dur": 2.3, "ko": "", "en": "\"Then I'll end it in there.\"", "y": 690},
        {"start": beat(105) + 0.5, "dur": 3.6, "ko": "구미호가 기다린다", "en": "The nine-tailed fox is waiting."},
    ],
    "end_overlay": {"start": round(t - 5.3, 2), "logo": S.replace("trailer/", "") + "upload/library_logo.png", "ko": "Steam에서 찜하기", "en": "Wishlist on Steam"},
    "music": "C:/workspace/joseon-assets/reports/1432/music/A1_919da79c.wav",
    "music_duck": [[round(vo1 - 0.1, 2), round(vo1 + 5.1, 2), -6], [round(beat(13) - 0.05, 2), round(beat(35) - 0.05, 2), -8],
                   [round(beat(68) - 0.05, 2), round(beat(82) - 0.05, 2), -8], [round(vo2 - 0.1, 2), round(vo2 + 5.2, 2), -6],
                   [round(beat(96) - 0.05, 2), round(beat(102) - 0.05, 2), -8]],
    "music_offset": 0, "music_gain_db": 0, "game_gain_db": -9, "music_fade_out": 2.0,
    "fade_in": 0.15, "fade_out": 1.2,
}
json.dump(plan, open("C:/workspace/joseon-assets/reports/1432/tools/plan_v7.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
