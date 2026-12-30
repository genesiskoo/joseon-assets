extends E2eScenario
const RES = preload("res://world/town_residents.gd")
const D = "C:/workspace/joseon-assets/reports/1586/"
var mode = OS.get_environment("ART1586")
var plans = {}
var actors = []
var lvl
var hero
func timeout_sec() -> float:
	return 3600.0
func area_title_on() -> bool:
	return false
func xyz(v):
	return [v.x,v.y,v.z]
func save(path, value):
	var fd = FileAccess.open(D+path,FileAccess.WRITE)
	fd.store_string(JSON.stringify(value))
	fd.close()
func run():
	await t.close_all()
	RES.armed = true
	NpcIdleLife.armed = false
	hero = t.player()
	hero.combat.invuln_left = 6500.0
	t.main.hud_label.visible = false
	if mode != "scan":
		plans = JSON.parse_string(FileAccess.get_file_as_string(D+"positions.json"))
	for sd in [1,23]:
		GameState.run_seed = sd
		for id in AreaDb.ids():
			var def = AreaDb.get_def(id)
			for f in (range(1, def.floors+1) if def.is_dungeon() else [0]):
				var key = "%s_%d_%d" % [id,f,sd]
				if mode != "scan" and not plans.has(key): continue
				print("BEGIN ",key)
				GameState.set_class(&"gwisae" if mode=="second" else &"doho")
				if def.is_town(): GameState.flags[Quest.den_flag("heukrang_gul")] = (sd==23)
				t.main.load_area(id,f,Level.SpawnHint.DEFAULT)
				lvl = t.level()
				if def.is_town() and not lvl.has_node("TownResidents"):
					var res = RES.new()
					res.name = "TownResidents"
					res.configure(t.main)
					lvl.add_child(res)
				for e in lvl.find_children("*","Enemy",true,false):
					e.set_physics_process(false)
					if "_intro_sent" in e: e._intro_sent=true
				await t.frames(8)
				await capture(key)
				print("DONE ",key)
	t.check(true,"전 구간 완료")
func grab():
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	return t.tree.root.get_viewport().get_texture().get_image()

func capture(key):
	t.main.get_node("HUD").visible=false
	t.main.hud_label.visible=false
	for step in plans[key]:
		var id=step[1]
		var at=Vector3(step[0][0],0,step[0][1])
		var base=D+mode+"/"+id
		hero.stop_moving()
		hero.teleport_to(at)
		t.camera().snap_to_target()
		await t.frames(8)
		GameState.set_class(StringName(step[2]))
		hero.sync_class_body()
		await t.frames(5)
		t.camera().snap_to_target()
		var oldp=t.tree.paused
		t.tree.paused=true
		var olds=Engine.time_scale
		Engine.time_scale=0
		for l in lvl.find_children("*","Label3D",true,false): l.visible=false
		var image=await grab()
		t.check(image.get_width()==1280 and image.get_height()==720 and t.camera().size==11.0,"camera "+id)
		var light=lvl.get_node("CharShadowPos")
		var neg=lvl.get_node("CharShadowNeg")
		t.check(light.light_energy==neg.light_energy and neg.light_negative and not light.light_negative,"shadow pair")
		print("SHOT ",id," ",hero.global_position," E=",light.light_energy," cam=",t.camera().global_position)
		image.save_jpg(base+".jpg",0.95)
		Engine.time_scale=olds
		t.tree.paused=oldp
		t.check(hero.global_position.distance_to(at)<0.02,"좌표 "+id)
