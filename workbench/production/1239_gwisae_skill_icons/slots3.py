# #1239 v3 — 작은 칸(34px)에서 읽히게: 밝은 큰 획 하나 + 탈 색 한 점 + 무늬 없는 검은 바탕
import json, pathlib
COMMON = """Create ONE square production skill-icon illustration for Joseon Hunters, a Korean dark fantasy ARPG (fictional Joseon). It is a 128x128 asset shown inside a tiny 40x40 skill cell (34x34 drawing area), often dimmed to 40 percent opacity, so READABILITY AT 34 PIXELS IS THE FIRST RULE.
HOW TO READ AT 34 PX (copy this from images 3-5, the most readable icons of the set):
- ONE giant bright focal shape: a bold, thick, near-pure-white ivory dry-brush stroke or bright object, covering roughly 40-60 percent of the square, clearly the brightest thing in the image, like the huge white sword-slash strokes in images 3 and 4 or the glowing talisman in image 5.
- ONE vivid tree-colour accent (given below), saturated and clearly visible, never muddy or dark.
- Everything else is a plain, quiet, near-black background: smooth dark ink wash, NO hatching, NO diagonal streak texture, NO busy pattern, NO small background figures, NO crowds of enemies. At most three elements in total.
- Strong value contrast: brightest whites directly against the deepest blacks. Thick strokes, big simple shapes, nothing thin or fiddly.
- Imagine the icon shrunk to the size of a fingernail: the main shape and the colour accent must still be instantly recognizable.
Medium: rough broad dry-brush ink painting like the attached icons, matte, full-bleed square filled edge to edge, feathered dark edges, important shapes inside the central 88 percent. No added border, plaque, frame, text, letters, numbers, badge, watermark or title. No glossy CGI, photoreal skin, neon, western magic circle, western armor, ninja, samurai, Japanese noh or kitsune masks, Japanese clothing, extra limbs.
If Gwisae appears: she is SECONDARY to the bright stroke, a large dark silhouette cropped close (upper body, arm or hand), not a small full-body figure. Identity = image 1 LEFT figure only (lean young Korean woman, long black high ponytail with crimson cord ties, black short split jacket, crimson hongsa cords at wrists, ONE short curved dagger of forearm length, never a long sword). Her face is ALWAYS fully covered by the carved Korean talchum wooden mask named below; NEVER a bare face, skin of the face, lips or real eyes. Ignore image 1's close-up and label.
REFERENCE ROLES: image 1 = Gwisae identity (left figure). image 2 = adopted brush source: painting medium and square-edge treatment only. images 3-5 = adopted icons of the same game (slash, first cut, fire talisman): match their stroke weight, brightness and contrast, the giant white focal stroke, the dark plain background; do not copy their layouts or their male hat-wearing character."""

BRANCH = {
 "gaksi": "TREE COLOUR (gaksi-mask tree — sal poison, agile): vivid violet-purple ink smoke ('sal'), clearly purple even when tiny. Mask when worn: GAKSI bride mask — ivory-white oval carved wooden mask, closed crescent eyes, red dots on forehead and cheeks, small red painted lips, expressionless.",
 "yangban": "TREE COLOUR (yangban-mask tree — thrown daggers, taunt): vivid crimson-red hongsa thread, clearly red even when tiny; bright cold-steel daggers. Mask when worn: YANGBAN nobleman mask — ochre-brown carved wooden mask with a broad carved laughing grin and a separate hinged chin, matte painted wood with a hard carved outline; unmistakably a mask, not a smiling human face.",
 "nojang": "TREE COLOUR (nojang-mask tree — mark, execution): vivid vermilion seal-ink red; executions also use bright matte gold-leaf. Mask when worn: NOJANG old-monk mask — black carved wooden mask with sparse pale spots and deep hollow eye holes, grave and silent.",
}

SLOTS = {
 "gw_kkaekki": ("gaksi", "two quick dagger stabs, the second carries sal poison.",
   "Two huge thick parallel bright-ivory stab streaks thrusting diagonally from the lower left to the upper right, ending at the point of a short curved steel dagger; the second streak is wrapped in vivid violet smoke. Gwisae's dark arm and the ivory gaksi mask cropped at the lower-left corner."),
 "gw_sal_dagger": ("gaksi", "one thrown dagger coated in sal; target rots over time.",
   "One big throwing dagger with a bright ivory-steel blade flying diagonally across the square, a thick vivid violet smoke trail streaming behind it, violet drops falling from the blade."),
 "gw_salpan": ("gaksi", "an acrobatic forward tumble roll that poisons what it passes.",
   "A huge bright-ivory circular brush swoosh, almost a full circle, with Gwisae's dark curled tumbling silhouette inside it (ponytail whipping), a vivid violet smoke trail along the bottom where she rolled."),
 "gw_geumeum_hide": ("gaksi", "vanishes under the dark of a moonless night.",
   "The ivory-white gaksi mask LARGE at the centre (about 40 percent of the square), the brightest shape, its lower half dissolving into black ink, vivid violet mist curling around its edges, a thin bright waning-moon sliver above."),
 "gw_layered_sal": ("gaksi", "(passive) sal poison stacks up to three layers.",
   "A vertical bright ivory-steel dagger blade at the centre, three big thick vivid violet smoke rings stacked around it from bottom to top, each ring clearly separate."),
 "gw_sal_spread": ("gaksi", "(passive) when a poisoned enemy dies, its sal spreads to neighbours.",
   "A bright ivory ink splash burst at the centre, thick vivid violet tendrils branching outward from it toward the four corners like spreading veins."),
 "gw_crescent": ("gaksi", "(passive) ambush strikes always crit.",
   "One huge bright ivory crescent-moon-shaped dagger blade arc sweeping across the whole square, a single sharp white glint at its point, a thin vivid violet mist under it."),
 "gw_geumeum_night": ("gaksi", "(ultimate) screen darkens; she blinks between six enemies striking each from behind.",
   "Six bold bright-ivory crescent slash marks arranged in a ring around a pitch-black centre, vivid violet smoke swirling between them. Big strokes, not thin."),
 "gw_fan_blades": ("yangban", "throws five daggers in a fan; they fly out and return.",
   "Five large bright steel daggers spreading outward in a fan from the lower centre, points outward, each with a thick vivid crimson thread looping back to the base. The daggers are big and bright."),
 "gw_shout": ("yangban", "a boastful bellow that taunts nearby enemies.",
   "The ochre yangban carved wooden mask large at the centre with its hinged chin dropped open as if bellowing, three huge bold bright-ivory shout arcs bursting outward from it, a vivid crimson cord at the edge."),
 "gw_yangban_mastery": ("yangban", "(passive) more daggers per fan throw, wider reach.",
   "A folding fan made of big bright steel dagger blades opened wide in a half circle, vivid crimson cords tied at the pivot, plain dark background."),
 "gw_blade_return": ("yangban", "(passive) returning daggers restore edge.",
   "One big bright steel dagger at the end of a thick vivid crimson thread that sweeps in a huge U-turn arc across the square back to its start, a bright white glint where it returns."),
 "gw_bounce": ("yangban", "one dagger ricochets between enemies up to seven times.",
   "One bright steel dagger at the head of a thick bright-ivory zig-zag streak that bounces three times across the square, a vivid crimson thread following the zig-zag."),
 "gw_net": ("yangban", "throws a net of crimson thread that slows enemies in a cone.",
   "A huge vivid crimson thread net flung open in a wide cone covering most of the square, thick bright knots, Gwisae's dark throwing hand cropped at the lower corner."),
 "gw_bluster": ("yangban", "(passive) more damage for every enemy around her.",
   "The ochre yangban carved wooden mask at the centre, the brightest warm shape, encircled by a bold ring of bright steel dagger points facing outward, vivid crimson cord tied under the chin."),
 "gw_ring": ("yangban", "(ultimate) a ring of spinning daggers cuts everything around her.",
   "A huge bright-ivory circular whirl of spinning daggers filling the square like a whirlwind ring, vivid crimson threads linking them, dark empty centre."),
 "gw_mark": ("nojang", "marks one enemy with a red seal; marked enemies take more damage.",
   "A big vivid vermilion square seal-stamp impression (illegible red seal marks, about 45 percent of the square) freshly pressed at the centre, a bold bright-ivory brush swipe behind it, a few red ink drops."),
 "gw_nape": ("nojang", "leaps behind a marked enemy and slashes from behind.",
   "A huge bright-ivory curved slash crossing diagonally behind the neck of a dark hunched enemy silhouette, a small plain vivid vermilion round seal dot (a blank red circle, no character) above its head, Gwisae's dark arm with the dagger cropped at the edge."),
 "gw_heavy": ("nojang", "a slow heavy downward chop that builds edge.",
   "One massive thick vertical bright-ivory downward slash from the top to the bottom of the square, a big bright cracked ground splash at the bottom, a vivid vermilion fleck in the splash."),
 "gw_nojang_mastery": ("nojang", "(passive) more damage against wounded enemies and bosses.",
   "The black nojang carved wooden mask large at the centre, popping out against a huge bold bright-ivory dry-brush swipe painted behind it like a halo, sparse pale spots on the mask, a vivid vermilion seal dot at its brow."),
 "gw_curtain": ("nojang", "an execution that cleaves weakened enemies in two with a gold flash.",
   "A dark enemy silhouette split cleanly in two by one thick bright gold-leaf vertical line from top to bottom, the two halves separating, bright gold flecks bursting from the cut."),
 "gw_broken_line": ("nojang", "(passive) kills reset the leap and move the mark onward.",
   "A thick vivid crimson-vermilion thread stretched across the square, snapped in the middle by a bold bright-ivory slash, the two cut ends recoiling apart."),
 "gw_sal_pierce": ("nojang", "(passive) marked enemies lose sal resistance.",
   "A big vivid vermilion seal mark pierced straight through by a long bright ivory-steel needle blade, thick violet smoke threading through the hole."),
 "gw_finale": ("nojang", "(ultimate) executes up to eight weakened enemies in sequence.",
   "Many bold bright gold-leaf vertical cut lines falling like a curtain of rain across a black stage, the black nojang mask small at the bottom centre. NO red glyph, NO Chinese character anywhere."),
}

def prompt(sid):
    br, meaning, comp = SLOTS[sid]
    return f"{COMMON}\n{BRANCH[br]}\n\nSKILL: {sid} - {meaning}\nCOMPOSITION: {comp}\nOutput only ONE complete square icon, not alternatives or a sheet."

if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "prompts"
    for sid in SLOTS:
        (out / f"C_{sid}.txt").write_text(prompt(sid), encoding="utf-8")
    print(len(SLOTS))
