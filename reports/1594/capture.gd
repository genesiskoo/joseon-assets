extends E2eScenario
const D = "C:/workspace/joseon-assets/reports/1594/"
var mode = OS.get_environment("ART1594")
var plan = {}
var hero
var lvl
func timeout_sec() -> float:
	return 1800.0
func area_title_on() -> bool:
	return false
func run():
	await t.close_all()
	hero = t.player()
	GameState.set_class(&"doho")
	hero.combat.invuln_left = 6500.0
	t.main.get_node("HUD").visible = false
	t.main.hud_label.visible = false
	if mode != "scan":
		plan = JSON.parse_string(FileAccess.get_file_as_string(D+"positions.json"))
	for sd in [1,23,317,593,7,11]:
		var key = str(sd)
		if mode != "scan" and not plan.has(key):
			continue
		GameState.run_seed = sd
		t.main.load_area(&"daseot_neunggol",0,Level.SpawnHint.FROM_ENTRY,&"south")
		lvl = t.level()
		var n = 0
		for e in lvl.find_children("*","Enemy",true,false):
			e.set_physics_process(false)
			if "_intro_sent" in e: e._intro_sent = true
			print("FOE ",key," ",n," ",e.def.id," ",e.rank," ",e.global_position," ",e.hp," ",e.def.display_name," ",e.def.model.id)
			n += 1
		await t.frames(6)
		if mode == "scan":
			var cells := []
			for y in lvl.map.h:
				var row := ""
				for x in lvl.map.w:
					var p := Vector2i(x,y)
					row += str(lvl.map.get_cell(p)) if lvl.map.is_walkable(p) else "-"
				cells.append(row)
			var fh := FileAccess.open(D+"scan/"+key+".json",FileAccess.WRITE)
			fh.store_string(JSON.stringify(cells))
			fh.close()
		else:
			for item in plan[key]:
				await grab(item)
	t.check(true,"검사 마침")
func grab(item):
	var at = Vector3(item[1],0,item[2])
	var id = item[0]
	hero.stop_moving()
	hero.teleport_to(at)
	t.camera().snap_to_target()
	t.main.weather.begin(GameState.run_seed,GameClock.now-float(item[4]))
	t.main.weather.sample(GameClock.now)
	lvl.apply_weather(t.main.weather)
	await t.frames(43)
	t.camera().snap_to_target()
	var cam = t.camera()
	var osize = cam.size
	cam.size = item[3]
	await t.frames(3)
	var rain = lvl.find_children("RegionRain","",true,false)
	t.check(rain.size()==1 and rain[0].emitting==(int(item[4])==45),"날씨 "+id)
	var oldp = t.tree.paused
	t.tree.paused = true
	var olds = Engine.time_scale
	Engine.time_scale = 0
	for l in lvl.find_children("*","Label3D",true,false): l.visible = false
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var picture = await t.tree.root.get_viewport().get_texture().get_image()
	print("SHOT ",id," ",hero.global_position," cam=",cam.global_position," zoom=",cam.size," sky=",item[4])
	t.check(picture.get_width()==1280 and picture.get_height()==720 and is_equal_approx(cam.size,item[3]),"카메라 "+id)
	t.check(picture.save_jpg(D+mode+"/"+id+".jpg",0.965)==OK,"저장 "+id)
	cam.size=osize
	Engine.time_scale=olds
	t.tree.paused=oldp
	t.check(hero.global_position.distance_to(at)<0.02,"좌표 "+id)
