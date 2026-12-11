# #1490 쇠부리 폐광 R3 — 입력 그림 문장 (Codex CLI `gpt-5.6-sol` · 12-11)

기획 = 게임 저장소 `docs/design/region_soeburi_2026-11-17.md` §7 · 바이블 `modeling_bible.md` §3.1. 종류당 A/B 2장 · 묶음 다섯(b1~b5).
돌린 법 = 저장소 밖 빈 폴더에서 `codex exec --skip-git-repo-check -s workspace-write -m gpt-5.6-sol -c service_tier=default "<묶음 글>"`.

## b1

Use your built-in image generation tool to create 4 separate images. Save each as a PNG file in the current folder with exactly the given file name. Do not write any code. Do not read other files.

Every image uses this frame: "Game asset concept, a single object isolated on a plain light grey background: <OBJECT>. Three-quarter view from slightly above, matte, soft even lighting, no cast shadow, no people, no scenery, no ground, no fire, no smoke, no glow. Muted, desaturated dark-fantasy colors, hand-painted look, prop from an abandoned Korean Joseon-era iron mine and smelting works. Wood is very dark brown-black weathered timber with visible grain and slightly lighter worn edges. Iron is dull dark rough iron with rust, no shine. Chunky bold shapes that read from far away, thick members, no thin strings or dangling ropes. No blood, no writing." Square 1:1 image. The object must be whole, centered, filling about 70% of the frame, nothing cut off at the edges.

1. mine_frame_a.png - OBJECT: a mine tunnel support frame, three-quarter front view (about 3.2 m wide, 2.4 m tall): two very thick rough-hewn timber posts joined by one heavy cross beam resting on top, a short thick diagonal brace at each upper corner, each post standing on a flat grey stone. An open empty doorway shape with nothing inside it. One single piece.
2. mine_frame_b.png - OBJECT: a mine tunnel support frame, three-quarter front view (about 3.2 m wide, 2.4 m tall): two very thick round log posts leaning slightly inward, a heavy squared cross beam notched onto their tops with its ends sticking out past the posts, a thick wooden wedge block under each beam end, a short thick diagonal brace at each upper corner. An open empty doorway shape with nothing inside it. One single piece.
3. mine_frame_broken_a.png - OBJECT: a collapsed mine tunnel support frame (compact, about 1.6 m wide, 1.4 m tall): one very thick timber post still standing but cracked, the other post snapped off near its base, the heavy cross beam fallen diagonally with one end still on the standing post and the other end on the ground, a heap of big grey-brown rubble stones piled around the base. One single compact piece.
4. mine_frame_broken_b.png - OBJECT: a collapsed mine tunnel support frame (compact, about 1.6 m wide, 1.0 m tall): two very thick timber posts both snapped into short splintered stumps, the heavy cross beam lying across a heap of big grey-brown rubble stones, one broken diagonal brace sticking up out of the heap. One single compact piece.

When all 4 PNG files exist, list them and stop.

## b2

Use your built-in image generation tool to create 4 separate images. Save each as a PNG file in the current folder with exactly the given file name. Do not write any code. Do not read other files.

Every image uses this frame: "Game asset concept, a single object isolated on a plain light grey background: <OBJECT>. Three-quarter view from slightly above, matte, soft even lighting, no cast shadow, no people, no scenery, no ground, no fire, no smoke, no glow. Muted, desaturated dark-fantasy colors, hand-painted look, prop from an abandoned Korean Joseon-era iron mine and smelting works. Wood is very dark brown-black weathered timber with visible grain and slightly lighter worn edges. Iron is dull dark rough iron with rust, no shine. Chunky bold shapes that read from far away, thick members, no thin strings or dangling ropes. No blood, no writing." Square 1:1 image. The object must be whole, centered, filling about 70% of the frame, nothing cut off at the edges.

1. ore_basket_a.png - OBJECT: a sturdy round wicker basket heaped full of iron ore (about 0.6 m wide, 0.55 m tall, knee high): very thick coarse dark woven bush-clover withes, a thick rim hoop, two stubby thick handles, piled above the rim with chunky angular dark reddish-black ore rocks. One single piece.
2. ore_basket_b.png - OBJECT: a tall tapered wicker carrying basket heaped full of iron ore (about 0.5 m wide, 0.65 m tall, knee high): very thick coarse dark woven withes over four thick wooden ribs, a thick wooden rim hoop, piled above the rim with chunky angular dark reddish-black ore rocks. No straps. One single piece.
3. ore_pile_a.png - OBJECT: a low wide heap of iron ore rocks (about 1.2 m wide, only ankle to shin high, flat low mound): chunky angular dark reddish-black stones with dull rust-red streaks, bigger rocks in the middle and smaller ones at the rim. One single low piece.
4. ore_pile_b.png - OBJECT: a low wide heap of iron ore rocks (about 1.2 m wide, only ankle to shin high, flat low mound): a few large flat dark slabs and many fist-sized dark reddish-black chunks, one rock cracked open showing a dull dark red inside. One single low piece.

When all 4 PNG files exist, list them and stop.

## b3

Use your built-in image generation tool to create 4 separate images. Save each as a PNG file in the current folder with exactly the given file name. Do not write any code. Do not read other files.

Every image uses this frame: "Game asset concept, a single object isolated on a plain light grey background: <OBJECT>. Three-quarter view from slightly above, matte, soft even lighting, no cast shadow, no people, no scenery, no ground, no fire, no smoke, no glow. Muted, desaturated dark-fantasy colors, hand-painted look, prop from an abandoned Korean Joseon-era iron mine and smelting works. Wood is very dark brown-black weathered timber with visible grain and slightly lighter worn edges. Iron is dull dark rough iron with rust, no shine. Chunky bold shapes that read from far away, thick members, no thin strings or dangling ropes. No blood, no writing." Square 1:1 image. The object must be whole, centered, filling about 70% of the frame, nothing cut off at the edges.

1. ore_vein_rock_a.png - OBJECT: a tall rough rock outcrop that stands against a mine wall, three-quarter front view (about 1.5 m wide, 1.6 m tall): dark grey-brown stone with three thick diagonal bands of dull rust-red iron ore running across its face, rough pick marks cut into it, a flat back. One single solid piece.
2. ore_vein_rock_b.png - OBJECT: a tall blocky quarried rock face that stands against a mine wall, three-quarter front view (about 1.5 m wide, 1.6 m tall): dark grey-brown stone cut into two rough stepped ledges by pickaxes, thick bands of dull rust-red iron ore showing in the cut faces, a few ore chunks fused at its foot, a flat back. One single solid piece.
3. tool_rack_a.png - OBJECT: a wooden rack of smelting and mining tools, three-quarter front view (about 1.6 m wide, 1.5 m tall): two thick posts on heavy feet joined by two thick cross rails with fat wooden pegs, holding one pair of large iron tongs, one heavy sledge hammer and one pickaxe upright side by side. Tools are oversized and chunky. Nothing on the floor around it. One single piece.
4. tool_rack_b.png - OBJECT: a wooden tool board for smelting and mining tools, three-quarter front view (about 1.6 m wide, 1.5 m tall): a solid wall of thick dark planks standing on two heavy feet, with fat wooden pegs holding one pair of large iron tongs, one heavy sledge hammer, one pickaxe and one square shovel flat against the planks. Tools are oversized and chunky. Nothing on the floor around it. One single piece.

When all 4 PNG files exist, list them and stop.

## b4

Use your built-in image generation tool to create 4 separate images. Save each as a PNG file in the current folder with exactly the given file name. Do not write any code. Do not read other files.

Every image uses this frame: "Game asset concept, a single object isolated on a plain light grey background: <OBJECT>. Three-quarter view from slightly above, matte, soft even lighting, no cast shadow, no people, no scenery, no ground, no fire, no smoke, no glow. Muted, desaturated dark-fantasy colors, hand-painted look, prop from an abandoned Korean Joseon-era iron mine and smelting works. Wood is very dark brown-black weathered timber with visible grain and slightly lighter worn edges. Iron is dull dark rough iron with rust, no shine. Chunky bold shapes that read from far away, thick members, no thin strings or dangling ropes. No blood, no writing." Square 1:1 image. The object must be whole, centered, filling about 70% of the frame, nothing cut off at the edges.

1. crucible_a.png - OBJECT: a squat thick-walled stone smelting crucible (about 0.6 m wide, knee high): a round pot of dark grey soot-stained stone on three stubby stone feet, a pouring lip, filled with cold black hardened slag, a heavy iron ladle with a thick short handle resting across its rim. Cold, unlit. One single piece.
2. crucible_b.png - OBJECT: a squat thick-walled clay smelting crucible sitting in a low ring of stacked stones (about 0.7 m wide, knee high): a round pot of dark baked clay with a cracked rim and a pouring lip, filled with cold black hardened slag, a heavy iron ladle with a thick short handle leaning against its side. Cold, unlit. One single piece.
3. gnawed_barrow_a.png - OBJECT: a wooden single-wheel mine barrow tipped over on its side (about 1.2 m long): thick plank tray and two thick handles, its iron wheel rim and iron bands gnawed away in ragged bite-shaped chunks as if eaten by a beast, the wood around the bites splintered. One single piece.
4. gnawed_barrow_b.png - OBJECT: a wooden single-wheel mine barrow tipped over on its side with its front half eaten away (about 1.2 m long): thick plank tray ending in ragged bite-shaped edges, the iron wheel half gone with big bite marks, two thick handles, a few dark ore chunks spilled against it. One single piece.

When all 4 PNG files exist, list them and stop.

## b5

Use your built-in image generation tool to create 2 separate images. Save each as a PNG file in the current folder with exactly the given file name. Do not write any code. Do not read other files.

Every image uses this frame: "Game asset concept, a single object isolated on a plain light grey background: <OBJECT>. Three-quarter view from slightly above, matte, soft even lighting, no cast shadow, no people, no scenery, no ground, no fire, no smoke, no glow. Muted, desaturated dark-fantasy colors, hand-painted look, prop from an abandoned Korean Joseon-era iron mine and smelting works. Wood is very dark brown-black weathered timber with visible grain and slightly lighter worn edges. Iron is dull dark rough iron with rust, no shine. Chunky bold shapes that read from far away, thick members, no thin strings or dangling ropes. No blood, no writing." Square 1:1 image. The object must be whole, centered, filling about 70% of the frame, nothing cut off at the edges.

1. seal_chain_stake_a.png - OBJECT: a broken giant iron sealing stake driven into a square grey stone block (about 1.2 m tall, 0.7 m wide): a massive square-section dull dark iron spike as thick as a thigh, its top snapped off and cracked, a thick iron ring collar near the top, and a short chain of five huge heavy iron links hanging from the ring and piled at its base, the last link broken open. One single piece.
2. seal_chain_stake_b.png - OBJECT: a broken giant iron sealing stake leaning in a cracked round grey stone base (about 1.2 m tall, 0.8 m wide): a massive square-section dull dark iron spike as thick as a thigh with plain deep grooves cut around it, bent and split at the top, a short chain of six huge heavy iron links wrapped once around it and lying broken on the base. One single piece.

When all 2 PNG files exist, list them and stop.
