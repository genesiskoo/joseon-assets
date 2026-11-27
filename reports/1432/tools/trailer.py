"""#1432 Steam 트레일러 편집 — Movie Maker 원본(capture_master.avi + CAPTURE 표지 로그)에서 컷을 잘라 붙이고
자막(한 · 영 두 줄) · 음악 · 끝 로고를 얹어 1080p mp4 한 개를 만든다. #497 edit.py(ILE 15·33초)를 일반화한 판.

- 컷 위치 = 장면 표식(CAPTURE <clip> BEGIN <frame>) + 장면 안 프레임(from · frames — 원본 fps 기준).
- 자막 = PIL로 그린 투명 PNG(Hahmlet) — 시각(start · dur, 결과 영상 초)마다 0.35초 페이드로 얹는다.
- 소리 = 게임 소리(game_gain_db · 컷 gain_db) + 음악(music · music_offset · music_gain_db · music_duck [[시작, 끝, dB]…] = 대사 동안 곡 낮춤) → 라우드니스 2패스(-14 LUFS · TP -1.5).
- 끝 = 마지막 컷 위에 로고 + 「찜하기」 줄을 페이드 인(end_overlay).
- 밝기 = grade(판 기본 · 컷마다 덮어쓰기) — ffmpeg 필터 글(예: "eq=gamma=1.3:saturation=1.08"). 시안 2 굴 평균 밝기 13~22 → 35 이상 목표.
- 편집 맛(시안 5 · PD 「달리기 모션이 짜쳐서 멋이 없다 → 편집빨로」) = 컷 칸 speed(빨리·느리게 · interp = 사이 프레임) ·
  blur(잔상 프레임 수) · zoom [[t, 배율]…](밀어 넣기·펀치 · zoom_c 중심) · flash(번쩍 초 | [초, 세기]) · freeze(끝 멈춤 초) · vignette.
- 보이스오버(시안 6 · PD 「마을 사람들과 대화를 더」) = vo [{file, start, dur?, gain_db?}] — 대사 음성 파일을 다른 컷 위에 깐다 ·
  game_duck [[시작, 끝, dB]…] = 그동안 게임 소리 낮춤.
- 카메라(시안 7 · PD 「줌이 아무 데나 리니어하게 천천히 — 엣지 있게」) = 컷 칸 cam {
    z [[t, 배율, 곡선]…] (곡선 = 그 키로 들어오는 구간: lin · out · out5(탁 꽂힘) · in · in5 · io · back(살짝 넘쳤다 돌아옴) · step(툭 끊어 바꿈)),
    at [가로, 세로] | [[t, 가로, 세로, 곡선]…] = 줌이 붙드는 점(피사체 — 화면 비율 0~1), shake [[t, 픽셀, 초]…] = 타격 흔들림(+ 순간 당김),
    pulse [세기, 주기, 첫 박] = 박마다 살짝 당김, mblur [[t0, t1, 세기]…] = 빠른 줌 구간 번짐, whip [[t0, t1, 세기]…] = 가로 번짐(휙 넘김),
    aberr [[t, 초, 픽셀]…] = 색 갈라짐(타격 순간), ss = 2면 두 배로 그려 줄임(느린 줌이 덜 떨림) }. 옛 zoom · zoom_c도 그대로 먹는다.
- 사용: python trailer.py plan.json out.mp4 [--preview]   (--preview = 빠른 인코드 · 라우드니스 1패스)
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FONT_KO = r"C:\workspace\joseon\assets\fonts\hahmlet\Hahmlet-Bold.ttf"
FONT_EN = r"C:\workspace\joseon\assets\fonts\hahmlet\Hahmlet-Medium.ttf"
INK = (238, 227, 201, 255)      # 한지 빛 글자
GOLD = (214, 178, 106, 255)     # 금니 (영어 줄)


def markers(log):
    out = {}
    for line in open(log, encoding="utf-8", errors="replace"):
        m = re.match(r"CAPTURE (\S+) (BEGIN|END) (\d+)", line.strip())
        if m:
            out.setdefault(m.group(1), {})[m.group(2)] = int(m.group(3))
    return out


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(" ".join(cmd)[:1500])
        print(r.stderr[-4000:])
        raise SystemExit(r.returncode)
    return r


def text_layer(path, ko, en, y_ko=845, ko_size=64, en_size=32):
    """아래 3분의 1 자막 — 글자 뒤 부드러운 먹 그림자(배경 띠 없이)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fk, fe = ImageFont.truetype(FONT_KO, ko_size), ImageFont.truetype(FONT_EN, en_size)
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(shadow)
    lines = [(ko, fk, INK, y_ko), (en, fe, GOLD, y_ko + ko_size + 22)] if en else [(ko, fk, INK, y_ko)]
    for s, f, col, y in lines:
        if not s:
            continue
        w = d.textlength(s, font=f)
        x = (W - w) / 2
        ds.text((x, y), s, font=f, fill=(0, 0, 0, 235), stroke_width=10, stroke_fill=(0, 0, 0, 235))
        d.text((x, y), s, font=f, fill=col)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    Image.alpha_composite(shadow, img).save(path)


def end_layer(path, logo, ko, en):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = Image.open(logo).convert("RGBA")
    lg = lg.crop(lg.getbbox())
    lw = 900
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    ly = 300 - lg.height // 2
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow.paste((0, 0, 0, 200), ((W - lw) // 2, ly), lg)
    glow = glow.filter(ImageFilter.GaussianBlur(24))
    img = Image.alpha_composite(img, glow)
    img.alpha_composite(lg, ((W - lw) // 2, ly))
    tmp = path + ".txt.png"
    text_layer(tmp, ko, en, y_ko=ly + lg.height + 40, ko_size=46, en_size=30)
    Image.alpha_composite(img, Image.open(tmp)).save(path)
    os.remove(tmp)


EASE = {"lin": "{u}", "out": "(1-pow(1-{u},3))", "out5": "(1-pow(1-{u},5))", "in": "pow({u},3)", "in5": "pow({u},5)",
        "io": "({u}*{u}*(3-2*{u}))", "back": "(1+2.70158*pow({u}-1,3)+1.70158*pow({u}-1,2))", "step": "0"}


def keyexpr(ks, default="lin"):
    """키 줄 [[t, 값, 곡선?]…] → ffmpeg 식(t = 컷 안 초). 곡선은 그 키로 들어오는 구간에 건다."""
    e = f"{ks[-1][1]}"
    for a, b in reversed(list(zip(ks, ks[1:]))):
        ez = b[2] if len(b) > 2 else default
        u = f"((t-{a[0]})/{max(b[0] - a[0], 1e-3):.4f})"
        e = f"if(lt(t,{b[0]}),{a[1]}+({b[1] - a[1]:.5f})*{EASE[ez].format(u=u)},{e})"
    return f"if(lt(t,{ks[0][0]}),{ks[0][1]},{e})"


def camera(cam):
    """컷 하나의 카메라 필터 글 — 줌(곡선) · 붙드는 점 · 흔들림 · 박 맥동 · 잔상 · 가로 번짐 · 색 갈라짐."""
    S = int(cam.get("ss", 1))
    px = W / 1920
    ze = keyexpr(cam.get("z", [[0, 1.0]]))
    sx, sy, bump = "0", "0", "0"
    for ts, amp, dur in cam.get("shake", []):
        a = amp * px
        env = f"{a:.2f}*between(t,{ts},{ts + dur:.3f})*pow(1-(t-{ts})/{dur},2)"
        sx += f"+{env}*(sin(107*(t-{ts}))+0.5*sin(182*(t-{ts})+1))/1.5"
        sy += f"+{env}*(cos(82*(t-{ts})+0.7)+0.5*sin(195*(t-{ts})))/1.5"
        bump += f"+{4.0 * a / W:.5f}*between(t,{ts},{ts + dur:.3f})*pow(1-(t-{ts})/{dur},2)"
    if cam.get("pulse"):
        amp, per, t0 = cam["pulse"]
        bump += f"+{amp}*exp(-mod(t-({t0})+{per * 64:.4f},{per})/0.11)"
    ze = f"max(1,({ze})+{bump})"   # 1 아래로 내려가면(back 곡선의 넘침) 화면보다 작아져 ffmpeg가 죽는다
    at = cam.get("at", [0.5, 0.45])
    if isinstance(at[0], list):
        ax = keyexpr([[k[0], k[1]] + k[3:4] for k in at], "io")
        ay = keyexpr([[k[0], k[2]] + k[3:4] for k in at], "io")
    else:
        ax, ay = at
    # crop의 iw · ih는 첫 프레임 크기에 멈춰 있다(scale eval=frame이 프레임마다 크기를 바꿔도) — 시안 5 · 6의 줌이 붙드는 점을 놓치고
    # 왼쪽 위로 쏠린 까닭. 남는 폭은 줌 식에서 직접 셈한다.
    mw, mh = f"(trunc({S * W}*({ze})/2)*2-{S * W})", f"(trunc({S * H}*({ze})/2)*2-{S * H})"
    f = (f"scale=w='trunc({S * W}*({ze})/2)*2':h='trunc({S * H}*({ze})/2)*2':eval=frame:flags=bicubic,"
         f"crop={S * W}:{S * H}:'max(0,min({mw},{mw}*({ax})+{S}*({sx})))':'max(0,min({mh},{mh}*({ay})+{S}*({sy})))',")
    if S != 1:
        f += f"scale={W}:{H}:flags=bicubic,"
    for t0, t1, n in cam.get("mblur", []):
        f += f"gblur=sigma={n * px:.1f}:steps=2:enable='between(t,{t0},{t1})',"   # tmix는 enable을 켜고 끌 때 시각이 꼬인다 → 짧은 번짐으로
    for t0, t1, sg in cam.get("whip", []):
        f += f"gblur=sigma={sg * px:.1f}:sigmaV=0.3:steps=2:enable='between(t,{t0},{t1})',"
    for t0, dur, d in cam.get("aberr", []):
        d = max(1, int(round(d * px)))
        f += f"rgbashift=rh={-d}:bh={d}:enable='between(t,{t0},{t0 + dur:.3f})',format=yuv420p,"
    return f


def main():
    plan_path, out = sys.argv[1], sys.argv[2]
    preview = "--preview" in sys.argv
    plan = json.load(open(plan_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(plan_path))
    work = os.path.join(base, "_work")
    os.makedirs(work, exist_ok=True)
    src_fps, fps = plan["src_fps"], plan.get("fps", plan["src_fps"])
    mks = {}
    inputs, fg = [], []
    k = len(plan["cuts"])
    total = 0.0
    for i, c in enumerate(plan["cuts"]):
        avi, log = c.get("avi", plan["avi"]), c.get("log", plan["log"])   # 컷마다 다른 녹화(끝 장면 따로 찍기)
        mk = mks.setdefault(log, markers(log))
        b = mk[c["clip"]]["BEGIN"]
        start, n = b + c["from"], c["frames"]
        end_limit = mk[c["clip"]].get("END", 10 ** 9)
        if start + n > end_limit:
            print(f"경고: {c['clip']} 컷이 장면 끝({end_limit})을 넘음 {start}+{n}")
        d_src = n / src_fps
        inputs += ["-ss", f"{start / src_fps:.6f}", "-t", f"{d_src:.6f}", "-i", avi]
        sp = c.get("speed", 1.0)                       # 재생 속도(1.4 = 빨리 · 0.5 = 느리게)
        frz = c.get("freeze", 0.0)                     # 끝 프레임 멈춤(초) — 막타 정지
        d = d_src / sp + frz                           # 결과 영상에서 이 컷의 길이
        crop = "crop={}:{}:{}:{},".format(*c["crop"]) if c.get("crop") else ""   # [w, h, x, y] — 끝 장면에서 메뉴 빼기 등
        grade = c.get("grade", plan.get("grade", ""))   # 밝기 보정(ffmpeg 필터 글) — 컷 칸이 판 칸을 이긴다 · "" = 그대로
        grade = grade + "," if grade else ""
        fx = ""
        if c.get("blur"):                              # 잔상 = 원본 프레임 몇 장 겹치기(뒤로 갈수록 진하게)
            nb = int(c["blur"])
            fx += f"tmix=frames={nb}:weights='{' '.join(str(2 ** j) for j in range(nb))}',"
        if sp < 1 and c.get("interp"):                 # 느리게 + 사이 프레임 만들기
            fx += f"minterpolate=fps={src_fps / sp:.3f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
        fx += f"setpts=(PTS-STARTPTS)/{sp},fps={fps},"
        if frz:
            fx += f"tpad=stop_mode=clone:stop_duration={frz},"
        cam = c.get("cam")
        if cam is None and c.get("zoom"):               # 옛 판(시안 5 · 6) — 선형 이음 · 중심 고정
            cam = {"z": [[t, z] for t, z in c["zoom"]], "at": c.get("zoom_c", [0.5, 0.75])}
        zoom = camera(cam) if cam else ""
        vig = f"vignette=angle={c['vignette']}," if c.get("vignette") else ""   # 가장자리 어둡게(라디안, 0.6 안팎)
        flash = ""
        if c.get("flash"):                             # 컷 첫머리 번쩍 = 밝기 확 올렸다 빠짐 — 초 또는 [초, 세기 0~1(기본 0.35)]
            fd, fa = (c["flash"], 0.35) if not isinstance(c["flash"], list) else c["flash"]
            flash = f"eq=brightness='{fa}*max(0,1-t/{fd})':eval=frame,"
        fg.append(f"[{i}:v]trim=end_frame={n},{fx}{crop}scale={W}:{H}:flags=lanczos,{zoom}{vig}{grade}{flash}setsar=1,format=yuv420p[v{i}]")
        gain = f"volume={c['gain_db']}dB," if c.get("gain_db") else ""   # 컷마다 게임 소리 덧(대사 컷 = 음성이 곡에 안 묻히게)
        tempo = f"atempo={sp}," if sp != 1.0 else ""
        apad = f"apad=pad_dur={frz}," if frz else ""
        fg.append(f"[{i}:a]atrim=end={d_src:.6f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,{tempo}{apad}{gain}"
                  f"atrim=end={d:.6f},afade=t=in:st=0:d=0.03,afade=t=out:st={d - 0.03:.6f}:d=0.03[a{i}]")
        total += d
    fg.append("".join(f"[v{i}][a{i}]" for i in range(k)) + f"concat=n={k}:v=1:a=1[vc][ac]")
    # 처음 · 끝 검은 페이드
    fade_out = plan.get("fade_out", 1.0)
    fg.append(f"[vc]fade=t=in:st=0:d={plan.get('fade_in', 0.8)},fade=t=out:st={total - fade_out:.6f}:d={fade_out}[vf]")
    vlast = "[vf]"
    idx = k
    layers = []
    for j, cap in enumerate(plan.get("captions", [])):
        p = os.path.join(work, f"cap_{j}.png")
        text_layer(p, cap["ko"], cap.get("en", ""), y_ko=cap.get("y", 735))  # 735 = HUD 구슬 · 행동 칸 위
        layers.append((p, cap["start"], cap["dur"]))
    eo = plan.get("end_overlay")
    if eo:
        p = os.path.join(work, "end.png")
        end_layer(p, eo["logo"], eo["ko"], eo.get("en", ""))
        layers.append((p, eo["start"], total - eo["start"]))
    for j, (p, st, du) in enumerate(layers):
        inputs += ["-loop", "1", "-framerate", str(fps), "-t", f"{du:.6f}", "-i", p]
        fo = min(0.35, du / 3)
        last = eo and j == len(layers) - 1
        fades = f"fade=t=in:st=0:d={0.6 if last else fo}:alpha=1" + ("" if last else f",fade=t=out:st={du - fo:.6f}:d={fo}:alpha=1")
        fg.append(f"[{idx}:v]format=rgba,{fades},setpts=PTS-STARTPTS+{st}/TB[l{j}]")
        fg.append(f"{vlast}[l{j}]overlay=eof_action=pass:format=auto[o{j}]")
        vlast = f"[o{j}]"
        idx += 1
    fg.append(f"[ac]volume={plan.get('game_gain_db', 0)}dB"
              + "".join(f",volume=enable='between(t,{x},{y})':volume={db}dB" for x, y, db in plan.get("game_duck", []))
              + "[ag]")
    alast = "[ag]"
    # 시안 6 — 보이스오버(vo): 대사 음성 파일을 다른 화면 위에 깐다 [{file, start, dur?, gain_db?}]
    vos = plan.get("vo", [])
    for j, vo in enumerate(vos):
        inputs += ["-i", vo["file"]]
        ms = int(round(vo["start"] * 1000))
        tr = f"atrim=end={vo['dur']}," if vo.get("dur") else ""
        fg.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,{tr}volume={vo.get('gain_db', 0)}dB,"
                  f"afade=t=out:st={max(0.0, vo.get('dur', 99) - 0.08):.3f}:d=0.08,adelay={ms}|{ms}[vo{j}]")
        idx += 1
    if vos:
        fg.append(f"{alast}" + "".join(f"[vo{j}]" for j in range(len(vos))) + f"amix=inputs={len(vos) + 1}:normalize=0:duration=first[agv]")
        alast = "[agv]"
    if plan.get("music"):
        inputs += ["-ss", f"{plan.get('music_offset', 0)}", "-t", f"{total:.6f}", "-i", plan["music"]]
        mfo = plan.get("music_fade_out", 2.0)
        fg.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={plan.get('music_gain_db', 0)}dB,"
                  + "".join(f"volume=enable='between(t,{x},{y})':volume={db}dB," for x, y, db in plan.get("music_duck", []))
                  + f"afade=t=in:st=0:d=0.3,afade=t=out:st={total - mfo:.6f}:d={mfo}[am]")
        fg.append(f"{alast}[am]amix=inputs=2:normalize=0:duration=first[amx]")
        alast = "[amx]"
        idx += 1
    fg.append(f"{alast}afade=t=out:st={total - fade_out:.6f}:d={fade_out}[af]")
    graph = os.path.join(work, os.path.basename(out) + ".filter.txt")
    open(graph, "w", encoding="utf-8").write(";\n".join(fg))
    nframes = int(round(total * fps))
    mid = os.path.join(work, os.path.basename(out) + ".mid.mkv")
    run(["ffmpeg", "-hide_banner", "-y", *inputs, "-filter_complex_script", graph, "-map", vlast, "-map", "[af]",
         "-frames:v", str(nframes), "-c:v", "libx264", "-preset", "veryfast" if preview else "fast", "-crf", "20" if preview else "8",
         "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", mid])
    target = plan.get("lufs", -14)
    r = run(["ffmpeg", "-hide_banner", "-i", mid, "-map", "0:a", "-af", f"loudnorm=I={target}:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"])
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ln = (f"loudnorm=I={target}:TP=-1.5:LRA=20:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000")
    venc = ["-c:v", "libx264", "-preset", "fast" if preview else "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-crf", "23" if preview else "16", "-maxrate", "40M", "-bufsize", "80M", "-g", str(fps), "-r", str(fps)]
    # 색 표준 맞추기 — Movie Maker 원본은 풀 범위 BT.601(yuvj420p)이라 그대로 내면 재생기 · 업로드 변환기에 따라 색 · 대비가 달라진다.
    # → 제한 범위 BT.709로 바꾸고 표시도 단다(colorspace 필터 = 변환 전후 평균 차 0.5 이하 · scale의 범위 변환은 2.4 어두워짐, 재어 봄).
    std = ["-vf", "colorspace=all=bt709:iall=bt601-6-625:irange=jpeg:range=tv:format=yuv420p"]
    run(["ffmpeg", "-hide_banner", "-y", "-i", mid, *std, *venc, "-af", ln, "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", out])
    os.remove(mid)
    r = run(["ffmpeg", "-hide_banner", "-i", out, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr[r.stderr.rindex("Summary:"):]
    print(" ".join(s.split())[:300])
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration,bit_rate,size:stream=codec_name,width,height,r_frame_rate",
             "-of", "compact", out])
    print(r.stdout.strip())


if __name__ == "__main__":
    main()
