# #1239 귀새 스킬 아이콘 — 칸별 그림 지시 (A = 인물 중심 · B = 큰 모티프 하나)
# 결 = #1157 도호 v3 아이콘 지시문(slots.py)을 그대로 잇는다. 귀새는 늘 탈을 쓴다(맨얼굴 금지).
import json, sys, pathlib

COMMON = """Create ONE square production skill-icon illustration for Joseon Hunters, a Korean dark fantasy ARPG (fictional Joseon). Intended 128x128 asset, shown inside a 40x40 skill cell (about 34x34 drawing area), so it must read at tiny size. Full-bleed square, opaque dark ink background, rough broad dry-brush ink painting like the attached adopted icons, matte restrained charcoal / near-black / ivory base. Crisp large silhouette and ONE dominant readable action or motif, broad quiet shapes instead of fine pattern noise. Keep important shapes inside the central 88 percent, feathered dark painted edges. The background must stay DARK (mostly near-black ink, as dark as the adopted icons); light ivory ink only on the main action, never a pale beige sky or a bright full-frame wash. Fill the whole square edge to edge; no circular vignette cut-out, no transparent or empty corners. No added border, plaque, icon frame, text, letters, numbers, UI badge, watermark or title; the UI draws its own frame. No glossy CGI, photoreal skin, neon glow, colored bloom, western magic circle, western armor, ninja, samurai, Japanese noh or kitsune masks, Japanese clothing, extra limbs.
If Gwisae appears: a lean young Korean woman assassin-performer of a talchum troupe, long black high ponytail with crimson cord ties, black short split jacket over deep purple inner robe, crimson hongsa cords at waist and wrists, dark trousers and boots, ONE short curved dagger (forearm length, NOT a long sword), two spare wooden masks hanging at her hip. Her face is ALWAYS fully covered by a carved Korean talchum wooden mask (the mask named for the tree below); NEVER show a bare human face, skin of the face, lips or real eyes. Use ONLY the LEFT full-body figure of image 1 for her identity and outfit, ignore the close-up and the label.
REFERENCE ROLES: image 1 = Gwisae G02 character board (left figure only, identity). image 2 = adopted skill-icon brush source: copy only painting medium, contrast, broad ink strokes and square-edge treatment, not its pose. images 3-5 = adopted icons of the same game (thrust, shadow blade, scatter): match their palette, darkness, figure scale and stroke weight so the new icon sits in the same set; do not copy their layouts or their male hat-wearing character."""

BRANCH = {
 "gaksi": "TREE COLOR LINE (각시탈 tree — sal poison and agile footwork): near-black ink with a dark violet-black miasma (검보라 먹, 'sal' curse smoke) as the only colour accent, a dull purple rim on it, cold silver steel on the dagger. Mask when worn: GAKSI bride mask — ivory-white oval wooden mask with closed crescent eyes, a red dot on the forehead and on each cheek, small red lips painted on the wood, expressionless.",
 "yangban": "TREE COLOR LINE (양반탈 tree — thrown daggers, area, taunt): near-black ink with crimson hongsa thread trails as the warm accent, bright cold steel glints on thrown daggers. Mask when worn: YANGBAN nobleman mask — ochre-brown carved wooden mask with a broad laughing crescent grin, crescent laughing eyes and a separate hinged chin, arrogant and boastful. It must read unmistakably as a CARVED WOODEN MASK, not a real smiling woman: flat matte painted wood with visible grain, a hard carved outline around the whole face where it meets the hair and the tied cords, the hinged chin piece visibly separate; the eyes are carved slits, no real teeth, no skin texture.",
 "nojang": "TREE COLOR LINE (노장탈 tree — mark and execution): near-black ink with dull vermilion seal-ink (인주) red stamp marks and, for executions only, a thin matte gold-leaf (금니) streak. Mask when worn: NOJANG old-monk mask — black wooden mask with sparse pale spots, deep-set hollow eyes, silent and grave.",
}

# id: (tree, 뜻, A, B)
SLOTS = {
 # ── 각시탈
 "gw_kkaekki": ("gaksi", "깨끼 (start active) — two quick dagger stabs; in the gaksi stance the second stab carries sal poison.",
   "Gwisae in gaksi mask lunging low in three-quarter view, the short curved dagger thrusting forward twice, shown as two sharp parallel stab streaks; the second streak trails a wisp of violet-black sal smoke. Figure dominant, like the adopted thrust icon.",
   "No figure. A single short curved dagger point-forward with two short sharp stab streaks behind its tip, the second streak dripping violet-black smoke. Simple emblem."),
 "gw_sal_dagger": ("gaksi", "살 묻은 비수 (active) — throws one dagger coated in sal; the struck enemy rots with damage over time.",
   "Gwisae in gaksi mask mid-throw, arm extended, a single dagger flying away from her hand trailing violet-black sal smoke.",
   "No figure. One throwing dagger flying diagonally across the icon, its blade wet with dripping violet-black sal ink, a smoky trail behind it."),
 "gw_salpan": ("gaksi", "살판 (active) — a forward acrobatic tumble roll three steps long, poisoning enemies it passes; next hit is an ambush.",
   "Gwisae in gaksi mask in a tight acrobatic forward roll / cartwheel low to the ground, body curled, ponytail and crimson cords whipping, a curved trail of violet-black smoke left along the ground behind her.",
   "No full figure. A curled tumbling silhouette shape inside a circular motion streak along the ground, violet-black smoke left behind. Strong 'roll forward' read."),
 "gw_geumeum_hide": ("gaksi", "그믐 숨기 (active) — vanishes for four seconds under the dark of the moonless night; the next hit is an ambush.",
   "Gwisae in gaksi mask half-dissolved into black ink darkness, only the ivory gaksi mask and the dagger edge visible, a thin dark crescent of a waning moon above.",
   "No figure. A floating ivory gaksi mask fading into solid black ink, almost swallowed by darkness, a very thin moon sliver above. Quiet stealth read."),
 "gw_layered_sal": ("gaksi", "겹살 (passive) — sal poison stacks up to three layers.",
   "Gwisae's gloved hand holding the curved dagger point-down, three stacked rings of violet-black sal smoke coiling around the blade. Compact passive emblem.",
   "No figure. Three overlapping swirls of violet-black sal ink smoke stacked on top of each other in a tight column, each darker than the last. Single emblem."),
 "gw_sal_spread": ("gaksi", "살 번짐 (passive) — when a sal-poisoned enemy dies its remaining sal spreads to nearby enemies.",
   "A dark enemy silhouette collapsing at the centre, violet-black sal smoke bursting outward from it toward two smaller enemy silhouettes at the edges.",
   "No figure. A single blot of violet-black sal ink at the centre spreading outward in branching vein-like tendrils that reach three small dots at the edges. Contagion read."),
 "gw_crescent": ("gaksi", "초승달 칼 (passive) — ambush strikes are always critical.",
   "Gwisae in gaksi mask behind a dark enemy silhouette, the curved dagger drawn in a silver crescent-moon arc across it.",
   "No figure. A curved dagger blade shaped like a thin silver crescent moon against black ink, a single bright cold glint at its point. Single emblem."),
 "gw_geumeum_night": ("gaksi", "그믐밤 (ultimate) — the screen darkens; she blinks between six enemies striking each from behind.",
   "Gwisae in gaksi mask striking in a dark night scene, several faint after-images of her in a ring around enemies, each leaving a silver crescent cut, a black moonless sky. The most powerful gaksi icon.",
   "No figure. Six silver crescent slash marks arranged in a ring in pitch-black ink night, violet-black smoke between them, a dead dark moon at the centre."),
 # ── 양반탈
 "gw_fan_blades": ("yangban", "부채 칼 (active) — throws five daggers in a fan; they fly out and then return, cutting again.",
   "Gwisae in yangban mask flinging her arm wide, five daggers spreading in a fan shape away from her hand, each trailing a crimson thread that curves back toward her.",
   "No figure. Five daggers spread in a fan like folding-fan ribs, points outward, crimson threads looping from each dagger back to a single point at the bottom. Strong fan read."),
 "gw_shout": ("yangban", "호통 (active) — a boastful bellow; enemies around her are taunted to attack her and lose heart.",
   "Gwisae in the laughing yangban mask, chest out, one arm flung wide in an arrogant boastful pose, shouting; a few thin ivory shout-arcs radiating from her mouth across a near-black background, small dark enemy silhouettes turned toward her. Figure large and dominant, background dark.",
   "No figure. The ochre laughing yangban mask large at the centre, chin hinged open as if bellowing, concentric ink shout-rings spreading out from it."),
 "gw_yangban_mastery": ("yangban", "양반 숙련 (passive) — more daggers per fan throw and wider reach.",
   "Gwisae's hand holding a fanned-out bundle of six daggers like a folding fan, crimson cords wrapped at the hilts. Compact passive emblem.",
   "No figure. A closed bundle of daggers opening like a folding fan, the yangban mask small at the pivot. Single emblem."),
 "gw_blade_return": ("yangban", "칼 회수 (passive) — returning daggers that hit restore edge (예기).",
   "Gwisae catching a returning dagger in her open hand, the dagger's crimson thread looping back in a U-shaped arc to her.",
   "No figure. A single dagger on a curved boomerang path, a crimson thread tracing a U-turn arc that loops back, ending at a small glint. Return read."),
 "gw_bounce": ("yangban", "너울 던지기 (active) — one dagger ricochets between enemies up to seven times.",
   "Gwisae in yangban mask after a throw, a single dagger zig-zagging between three dark enemy silhouettes, a crimson thread tracing its bounces.",
   "No figure. A single dagger at the end of a sharp zig-zag crimson thread path that bounces off several dark points across the icon. Ricochet read."),
 "gw_net": ("yangban", "줄 그물 (active) — throws a net of crimson hongsa thread that slows enemies in a cone.",
   "Gwisae in yangban mask casting a wide net of crimson thread forward in a cone, the net spreading open over dark enemy silhouettes.",
   "No figure. A wide crimson thread net spreading open in a fan / cone, knotted mesh catching a dark shape. Strong net read."),
 "gw_bluster": ("yangban", "허세 (passive) — more damage for every enemy around her.",
   "Gwisae in the laughing yangban mask standing arrogantly at the centre with arms crossed, surrounded by a ring of many dark enemy silhouettes. Compact passive emblem.",
   "No figure. The laughing yangban mask at the centre surrounded by a ring of small dark enemy eyes in the dark. Single emblem."),
 "gw_ring": ("yangban", "판 벌이기 (ultimate) — a ring of daggers spins around her for four seconds, taunting and cutting everything inside.",
   "Gwisae in yangban mask at the centre, a whirling ring of many daggers and crimson threads circling her, a staged arena of dark ground. The most powerful yangban icon.",
   "No figure. A full circular ring of spinning daggers linked by crimson thread, blades pointing along the circle, a dark empty centre stage."),
 # ── 노장탈
 "gw_mark": ("nojang", "점찍기 (active) — places a mark on one enemy (a red seal stamp over its head); marked enemies take more damage.",
   "Gwisae in the black nojang mask pointing two fingers at a dark enemy silhouette, a square vermilion seal stamp mark glowing faintly above the enemy's head.",
   "No figure. A single square vermilion seal-ink stamp impression (like a red Korean seal, illegible marks) pressed on black ink, a few red ink droplets around it. Single emblem."),
 "gw_nape": ("nojang", "덜미 잡기 (active) — leaps behind a (marked) enemy and slashes from behind.",
   "Gwisae in nojang mask appearing behind a dark enemy silhouette, gripping it by the back of the neck and drawing the dagger, a dashed ink leap streak behind her.",
   "No figure. A dark enemy silhouette seen from behind with a red seal mark over it, a curved dagger slash crossing its nape from behind. Ambush read."),
 "gw_heavy": ("nojang", "무거운 칼 (active) — a slow heavy downward chop that builds edge.",
   "Gwisae in nojang mask with both hands on the dagger raised high, about to bring it down in a heavy vertical chop, the ink streak of the chop dropping straight down.",
   "No figure. A single heavy vertical downward ink slash crashing onto the ground, a cracked ground splash at the bottom. Weight read."),
 "gw_nojang_mastery": ("nojang", "노장 숙련 (passive) — more damage against wounded enemies; against bosses, damage grows with missing life.",
   "The black nojang mask held in Gwisae's hand, the dagger behind it, quiet and grave. Compact passive emblem.",
   "No figure. The black nojang mask with sparse pale spots floating in ink darkness, a cracked half-broken enemy shape below it. Single emblem."),
 "gw_curtain": ("nojang", "막 내림 (active) — an execution strike that kills enemies under a life threshold outright (cleaves in two with a gold flash).",
   "Gwisae in nojang mask after a single decisive vertical cut, a dark enemy silhouette split cleanly in two by a thin gold-leaf line, the two halves separating.",
   "No figure. A single thin vertical gold-leaf line cutting straight down through black ink like a falling stage curtain cord, a few gold flecks drifting. Finality read."),
 "gw_broken_line": ("nojang", "끊긴 줄 (passive) — killing with the leap or execution resets the leap and moves the mark to the nearest enemy.",
   "A crimson thread snapped in the middle, one cut end flicking toward a second dark enemy silhouette where a red seal mark reappears.",
   "No figure. A taut crimson thread cut cleanly in two by a dagger edge, the two ends recoiling apart. Single emblem."),
 "gw_sal_pierce": ("nojang", "살 꿰기 (passive) — marked enemies lose sal resistance.",
   "A dagger point piercing through a vermilion seal mark, violet-black sal smoke seeping through the hole.",
   "No figure. A vermilion seal mark pierced by a thin needle-like blade, violet-black smoke threading through it. Single emblem."),
 "gw_finale": ("nojang", "마지막 마당 (ultimate) — executes up to eight weakened enemies in sequence across the screen.",
   "Gwisae in nojang mask standing still at the centre while a row of dark enemy silhouettes around her are each split by thin gold-leaf vertical lines. The most powerful nojang icon.",
   "No figure. Many thin gold-leaf vertical cut lines falling like a curtain across a dark stage, a single black nojang mask small at the bottom centre."),
}

def prompt(sid, var):
    br, meaning, a, b = SLOTS[sid]
    comp = a if var == "A" else b
    return f"{COMMON}\n{BRANCH[br]}\n\nSKILL: {sid} — {meaning}\nCOMPOSITION {var}: {comp}\nOutput only ONE complete square icon, not alternatives or a sheet."

if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "prompts"
    out.mkdir(exist_ok=True)
    for sid in SLOTS:
        for v in "AB":
            (out / f"{v}_{sid}.txt").write_text(prompt(sid, v), encoding="utf-8")
    json.dump({k: {"tree": v[0], "meaning": v[1], "A": v[2], "B": v[3]} for k, v in SLOTS.items()},
              open(out / "slots.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(SLOTS), "slots", len(SLOTS) * 2, "prompts")
