extends E2eScenario
## 개발일지 쇼츠 소재 촬영 (보드 #1501) — #1484 못골 주민 움직임 전/후 세로 영상.
## 게임 저장소에 커밋하지 않는다: 촬영용 작업 트리(전 = c22db80b3 · 후 = 5fddc1634)에만 복사해 쓰는 미추적 대본.
## 전·후가 같은 대본·자리·카메라를 쓴다. 「후」의 거닐기는 게임 규칙 그대로(굴림을 앞당기지 않는다) — 그래서 길게 찍고 구간을 고른다.
## 환경 변수: JOSEON_SHOOT_PAIR="i,j"(카메라가 볼 주민 둘 · 기본 0,1) · JOSEON_SHOOT_FOCUS="x,z"(직접 지정) · JOSEON_SHOOT_ZOOM(기본 1.0)
##           JOSEON_SHOOT_IDLE(주민만 보는 초 · 기본 30) · JOSEON_SHOOT_PASS=주민 번호(도호가 스쳐 지나갈 사람 · 기본 = 짝의 첫째)
## MARK 줄 = 영상 자를 프레임 번호.

const RESIDENTS := preload("res://world/town_residents.gd")
const LIFE_PATH := "res://actors/npc_idle_life.gd"
const KEEP_OFF := 3.6


func timeout_sec() -> float:
	return 300.0


func _env_f(key: String, d: float) -> float:
	var v := OS.get_environment(key)
	return float(v) if v != "" else d


func run() -> void:
	var life_scr: Variant = load(LIFE_PATH) if ResourceLoader.exists(LIFE_PATH) else null
	t.main.load_town(Level.SpawnHint.DEFAULT)
	await t.frames(6)
	var was_res: bool = RESIDENTS.armed
	RESIDENTS.armed = false   # 주민 한마디(말풍선) 끔 — 전·후 같은 조건
	if life_scr != null:
		life_scr.armed = true
	var lvl: Node = t.level()
	var res := lvl.get_node_or_null(^"TownResidents")
	if res == null:
		res = RESIDENTS.new()
		res.name = "TownResidents"
		res.configure(t.main)
		lvl.add_child(res)
	await t.frames(3)
	var hud := t.main.get_node_or_null("HUD")
	if hud != null:
		hud.set("visible", false)
	var people: Array[Node3D] = res.people()
	var pts: Array[Vector3] = []
	for p in people:
		pts.append(p.global_position)
	print("MARK people=%d %s" % [people.size(), str(pts)])
	for id in ["gapdol", "dallae", "jumo", "halmae", "eoksoe"]:
		var n := t.find_npc(id)
		if n != null:
			print("MARK npc %s %s" % [id, str(n.global_position)])
	if people.size() < 2:
		t.check(false, "주민이 둘보다 적다")
		return
	var pair := OS.get_environment("JOSEON_SHOOT_PAIR").split(",", false)
	var a := int(pair[0]) if pair.size() >= 1 else 0
	var b := int(pair[1]) if pair.size() >= 2 else 1
	var focus: Vector3 = (pts[a] + pts[b]) * 0.5
	var fx := OS.get_environment("JOSEON_SHOOT_FOCUS").split(",", false)
	if fx.size() == 2:
		focus = Vector3(float(fx[0]), 0.0, float(fx[1]))
	var park := _park_spot(lvl, pts, focus)
	var pk := OS.get_environment("JOSEON_SHOOT_PARK").split(",", false)
	if pk.size() == 2:
		park = Vector3(float(pk[0]), 0.0, float(pk[1]))
	await t.stand_at(park)
	var cam := t.camera()
	cam.focus_on(focus, 0.0)
	cam.zoom_to(_env_f("JOSEON_SHOOT_ZOOM", 1.0), 0.0)
	cam.snap_focus()
	await t.frames(4)
	var rect := t.tree.root.get_visible_rect()
	for i in people.size():
		var s: Vector2 = cam.unproject_position(pts[i] + Vector3(0, 0.9, 0))
		print("MARK screen %d %s in=%s" % [i, str(s.round()), str(rect.has_point(s))])
	print("MARK park %s screen %s rect %s" % [str(t.player().global_position), str(cam.unproject_position(t.player().global_position).round()), str(rect.size)])
	t.check(people.size() >= 3, "주민 수 ≥ 3 (%d)" % people.size())

	# ① 주민만 — 게임 규칙 그대로 둔다
	var idle := _env_f("JOSEON_SHOOT_IDLE", 30.0)
	print("MARK idle_start frame=%d" % Engine.get_frames_drawn())
	var until := GameClock.now + idle
	var moved: Array[float] = []
	moved.resize(people.size())
	moved.fill(0.0)
	var was_far: Array[bool] = []
	was_far.resize(people.size())
	was_far.fill(false)
	while GameClock.now < until:
		await t.frames(1)
		for i in people.size():
			var d := t.flat_dist(people[i].global_position, pts[i])
			moved[i] = maxf(moved[i], d)
			if d > 0.3 and not was_far[i]:
				was_far[i] = true
				print("MARK walk %d frame=%d" % [i, Engine.get_frames_drawn()])
			elif d < 0.1 and was_far[i]:
				was_far[i] = false
				print("MARK home %d frame=%d" % [i, Engine.get_frames_drawn()])
	print("MARK idle_end frame=%d moved=%s" % [Engine.get_frames_drawn(), str(moved)])

	# ② 도호가 주민들 사이를 걸어 지나간다 — 길 = JOSEON_SHOOT_PATH="x,z;x,z;…"(없으면 짝의 첫째 곁을 스친다)
	var way: Array[Vector3] = []
	for seg in OS.get_environment("JOSEON_SHOOT_PATH").split(";", false):
		var xz := seg.split(",", false)
		if xz.size() == 2:
			way.append(Vector3(float(xz[0]), 0.0, float(xz[1])))
	if way.is_empty():
		var by: Vector3 = people[a].global_position
		var dir: Vector3 = by - (t.player() as Node3D).global_position
		dir.y = 0.0
		dir = dir.normalized()
		var side := Vector3(-dir.z, 0.0, dir.x) * 1.4
		way = [by + side, by + side + dir * 4.0]
	print("MARK pass_start frame=%d" % Engine.get_frames_drawn())
	var seen := ""
	for wi in way.size():
		t.player().move_to(way[wi])
		var leg_until := GameClock.now + 6.0
		while GameClock.now < leg_until and t.flat_dist(t.player().global_position, way[wi]) > 0.6:
			await t.frames(1)
			if life_scr != null:
				var now := ""
				for life in t.tree.get_nodes_in_group(life_scr.GROUP):
					if life.watching:
						now += String(life.get_parent().name) + " "
				if now != seen:
					seen = now
					print("MARK watch [%s] frame=%d" % [seen.strip_edges(), Engine.get_frames_drawn()])
		print("MARK leg %d frame=%d at %s" % [wi, Engine.get_frames_drawn(), str(t.player().global_position)])
		await t.wait_game(_env_f("JOSEON_SHOOT_PAUSE", 0.0))   # 길목마다 잠깐 선다 — 누가 돌아보는지 읽을 틈
	await t.wait_game(_env_f("JOSEON_SHOOT_TAIL", 2.0))
	print("MARK pass_end frame=%d" % Engine.get_frames_drawn())
	cam.focus_clear(0.0)
	cam.zoom_to(1.0, 0.0)
	if hud != null:
		hud.set("visible", true)
	RESIDENTS.armed = was_res


## focus 에서 가장 가까운 걸을 수 있는 칸 중 모든 주민에게서 KEEP_OFF 밖.
func _park_spot(lvl: Node, pts: Array[Vector3], c: Vector3) -> Vector3:
	var best := c
	var best_d := INF
	for gx in range(-20, 21):
		for gz in range(-20, 21):
			var q := c + Vector3(float(gx) * 0.5, 0.0, float(gz) * 0.5)
			if not lvl.is_cell_walkable(Level.world_to_cell(q)):
				continue
			var ok := true
			for p in pts:
				if t.flat_dist(p, q) < KEEP_OFF:
					ok = false
					break
			var d := t.flat_dist(q, c)
			if ok and d < best_d:
				best_d = d
				best = q
	return best
