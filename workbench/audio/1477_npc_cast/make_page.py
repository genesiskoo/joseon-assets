"""#1477 성우 오디션 판 — index.html + mp3 파일(상대 경로). 본 녹음 맛보기 = raw mp3 몇 줄."""
import glob, html, json, os, shutil, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
AUD = r"C:\workspace\joseon-assets\workbench\audio\1477_npc_cast\audition"
WT = r"C:\workspace\joseon\.claude\worktrees\1477-npc-voice"
PAGE = os.path.join(HERE, "page")
os.makedirs(os.path.join(PAGE, "a"), exist_ok=True)
os.makedirs(os.path.join(PAGE, "r"), exist_ok=True)
m = json.load(open(os.path.join(AUD, "manifest.json"), encoding="utf-8"))
plan = json.load(open(glob.glob(os.path.join(WT, "tmp/audio1477/plans/*.json"))[0], encoding="utf-8"))
lines = {r["id"]: r for r in plan["lines"]}
ROLE_NOTE = {
    "dallae": "주모가 거둔 열 살 안팎 고아 여자아이 · 반말 섞인 어린 존댓말 · 48줄",
    "gapdol": "주모에게 홀린 들뜬 젊은 총각 · 하오체 · 38줄",
    "gaksi": "설화 「밥 짓는 이 누구요」의 우렁각시 · 조용히 기다리는 색시 · 3줄",
}
WHY = {
    "dallae": "2차(D~G) = 「더 어린 목소리」 요청으로 아이 캐릭터용 목소리 넷을 더 뽑았다. 잰 음높이는 D 299 · E 291 · F 278 Hz로 1차(A 250)보다 한 단 높다(G는 235로 비슷). E를 먼저 권한다 — D와 높이가 비슷하고 과장이 덜한 결로 등록돼 있다. 넷 다 외국어가 본바탕인 목소리라 한국어 발음이 어색하지 않은지 귀로 봐야 한다. 「열 살 아이」로 새 목소리를 지어 내는 길은 ElevenLabs 안전 규정이 막는다.",
    "gapdol": "A — 드라마 대사용으로 등록된 목소리(감정 폭). B·C는 내레이션·쇼츠 결이라 하오체가 낭독처럼 들릴 수 있다.",
    "gaksi": "A — 「고요하고 아련한」 결로 등록. B는 음이 높고 밝은 편, C는 따뜻한 낭독 결.",
}
REC = {"dallae": "E", "gapdol": "A", "gaksi": "A"}
BADGE = {("dallae", "A"): ' <em>1차 · 처음 녹음했던 성우</em>', ("dallae", "E"): ' <em>확정 · 지금 녹음된 성우</em>'}
SAMPLE = {
    "dallae": ["NPC_DALLAE_FIRST_1", "NPC_DALLAE_FIRST_3", "NPC_DALLAE_REPORT_2", "NPC_DALLAE_REPORT_5"],
    "gapdol": ["NPC_GAPDOL_FIRST_1", "NPC_GAPDOL_FIRST_4", "NPC_GAPDOL_BINYEO_1", "NPC_GAPDOL_TAKEN_2"],
    "gaksi": ["T01_AHA_2", "T01_DONE_A", "T01_DONE_B"],
}
for r in m["rows"]:
    shutil.copy(os.path.join(AUD, r["file"]), os.path.join(PAGE, "a", r["file"]))
cards = []
for role in ("dallae", "gapdol", "gaksi"):
    rows = [r for r in m["rows"] if r["role"] == role]
    name = rows[0]["role_name"]
    cands = []
    for tag in "ABCDEFG":
        rs = [r for r in rows if r["cand"] == tag]
        if not rs:
            continue
        btns = "".join('<button data-src="a/%s"><b>▶ 대사 %d</b><span>%s</span></button>' % (r["file"], r["line"], html.escape(r["text"])) for r in rs)
        f0 = sum(r.get("f0", 0) for r in rs) / len(rs)
        cands.append('<div class="cand%s"><h3>%s안 · %s%s</h3><p class="meta">%s · 잰 음높이 약 %d Hz</p>%s</div>' % (
            " rec" if tag == REC[role] else "", tag, html.escape(rs[0]["voice_name"]), BADGE.get((role, tag), ' <em>추천 · 지금 녹음된 성우</em>' if tag == "A" else (' <em>2차 · 더 어린 후보</em>' if tag in "DEFG" else "")),
            html.escape(rs[0]["desc"][:140] or "(등록 설명 없음)"), round(f0), btns))
    real = []
    for lid in SAMPLE[role]:
        src = glob.glob(os.path.join(WT, "tmp/audio1477b/raw" if role == "dallae" else "tmp/audio1477/raw", "**", lid + "_" + "?" * 64 + ".mp3"), recursive=True)
        if not src or lid not in lines:
            print("맛보기 없음", lid)
            continue
        shutil.copy(src[0], os.path.join(PAGE, "r", lid + ".mp3"))
        real.append('<button data-src="r/%s.mp3"><b>▶</b><span>%s</span></button>' % (lid, html.escape(lines[lid]["text"])))
    cards.append('<section><h2>%s</h2><p class="note">%s</p><div class="grid">%s</div><p class="why"><b>추천 근거</b> %s</p><h4>본 녹음 맛보기 (확정한 성우로 녹음한 진짜 게임 대사)</h4><div class="real">%s</div></section>' % (
        name, ROLE_NOTE[role], "".join(cands), WHY[role], "".join(real)))
page = """<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>성우 오디션 — 달래 · 갑돌 · 우렁각시 (#1477)</title>
<style>
:root{--bg:#16130f;--card:#211c16;--line:#3a3127;--ink:#ece3d2;--dim:#a89c86;--gold:#c9a45c;--on:#2d261c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Malgun Gothic","Apple SD Gothic Neo",sans-serif}
main{max-width:1080px;margin:0 auto;padding:28px 18px 80px}
h1{font-size:24px;margin:0 0 6px}h2{font-size:21px;margin:0;color:var(--gold)}h3{font-size:16px;margin:0 0 2px}h4{font-size:14px;margin:18px 0 8px;color:var(--dim);font-weight:600}
.lead{color:var(--dim);margin:0 0 22px}section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:0 0 18px}
.note{margin:2px 0 14px;color:var(--dim);font-size:14px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
@media(max-width:820px){.grid{grid-template-columns:1fr}}
.cand{border:1px solid var(--line);border-radius:8px;padding:12px;min-width:0}.cand.rec{border-color:var(--gold)}
.cand em{font-style:normal;font-size:12px;color:var(--gold);margin-left:4px}.meta{font-size:12.5px;color:var(--dim);margin:0 0 10px;min-height:3.2em}
button{display:flex;gap:10px;align-items:flex-start;width:100%;text-align:left;background:var(--on);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:9px 11px;margin:0 0 7px;font:inherit;font-size:14.5px;cursor:pointer}
button b{flex:none;color:var(--gold);font-weight:600}button:hover{border-color:var(--gold)}button.play{background:#3b3120;border-color:var(--gold)}
button:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.why{font-size:14px;margin:6px 0 0;color:var(--ink)}.why b{color:var(--gold);margin-right:6px}.real{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 12px}
@media(max-width:820px){.real{grid-template-columns:1fr}}
footer{color:var(--dim);font-size:13.5px}
</style></head><body><main>
<h1>성우 오디션 — 달래 · 갑돌 · 우렁각시</h1>
<p class="lead">카드 #1477 · 2026-12-04 · 같은 대사 두 줄을 후보들이 읽었습니다(게임과 같은 모델·설정). 금색 테두리 = 추천안. 달래는 「더 어린 목소리」 요청으로 2차 후보 넷(D~G)을 더해 E로 확정했고, 48줄을 E로 다시 녹음했습니다(아래 맛보기 = E). 갑돌·우렁각시는 A안으로 확정해 녹음을 마쳤습니다.</p>
__CARDS__
<footer>추천은 등록 설명과 기계로 잰 음높이로 고른 것입니다 — 실제 어울림은 귀로 들은 판정이 우선입니다. 한 번에 하나만 재생되고, 같은 단추를 다시 누르면 멈춥니다.</footer>
</main>
<script>
const audio=new Audio();let cur=null;
function stop(){audio.pause();if(cur){cur.classList.remove('play');cur=null}}
document.addEventListener('click',e=>{const b=e.target.closest('button[data-src]');if(!b)return;if(cur===b){stop();return}stop();cur=b;b.classList.add('play');audio.src=b.dataset.src;audio.play().catch(()=>stop())});
audio.onended=stop;
</script></body></html>""".replace("__CARDS__", "\n".join(cards))
open(os.path.join(PAGE, "index.html"), "w", encoding="utf-8").write(page)
files = [os.path.relpath(p, PAGE).replace("\\", "/") for p in glob.glob(os.path.join(PAGE, "**", "*.*"), recursive=True)]
json.dump(sorted(files), open(os.path.join(HERE, "page_files.json"), "w"), indent=0)
print(len(files), "files", sum(os.path.getsize(os.path.join(PAGE, f)) for f in files) // 1024, "KB")
print(json.dumps([{"as": f, "path": os.path.join(PAGE, f).replace("/", "\\")} for f in sorted(files)]))
