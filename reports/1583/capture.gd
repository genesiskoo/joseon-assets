extends E2eScenario
const RES = preload("res://world/town_residents.gd")
const D = "C:/workspace/joseon-assets/reports/1583/"
var mode = OS.get_environment("ART1581")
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
		image.save_jpg(base+".jpg",0.96)
		if id.begins_with('s'):
			var rect=Rect2i(530,190,220,220)
			var old={}
			for mi in hero.get_node("Visual").find_children("*","MeshInstance3D",true,false):
				if not mi.visible:continue
				old[mi]=mi.cast_shadow
				if mi.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:mi.visible=false
				else:mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			(await grab()).get_region(rect).save_png(base+"_on.png")
			var energy=light.light_energy
			if mode=="before" and id in ["s001","s003","s006","s037","s167","s177","s188","s149","s162"]:
				for test in [0.55,0.75,0.9,1.0,1.1,1.2]:
					light.light_energy=test
					neg.light_energy=test
					(await grab()).get_region(rect).save_png(base+"_"+str(test)+".png")
				light.light_energy=energy
				neg.light_energy=energy
			light.visible=false
			neg.visible=false
			(await grab()).get_region(rect).save_png(base+"_off.png")
			light.visible=true
			neg.visible=true
			for mi in old:
				mi.visible=true
				mi.cast_shadow=old[mi]
		else:
			var visible=[]
			var old={}
			var pts=[]
			for a in [hero]+lvl.find_children("*","Enemy",true,false):
				if a.global_position.distance_to(at)>10.0 or not a.is_visible_in_tree():continue
				var pt=t.camera().unproject_position(a.global_position)
				if pt.x<0 or pt.x>1280 or pt.y<0 or pt.y>775:continue
				pts.append([str(a.name),roundi(pt.x),roundi(pt.y),a.global_position.distance_to(at)])
				for n in a.get_node("Visual").find_children("*","GeometryInstance3D",true,false):
					if n.is_visible_in_tree():old[n]=n.material_override
			save(mode+"/"+id+".json",pts)
			for kind in ["normal","clear"]:
				if kind=="clear":
					for o in lvl.find_children("*","GeometryInstance3D",true,false):
						if o.visible and str(o.get_meta("prop_kind","")) in ["dead_tree","burnt_stump","pine","pine_b","pine_c","bamboo"]:
							visible.append(o)
							o.visible=false
				var mat=StandardMaterial3D.new()
				mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
				for n in old:n.material_override=mat
				var bright=await grab()
				mat.albedo_color=Color.BLACK
				var dark=await grab()
				bright.convert(Image.FORMAT_L8)
				dark.convert(Image.FORMAT_L8)
				var a1=bright.get_data()
				var a2=dark.get_data()
				for i in a1.size():a1[i]=255 if a1[i]>a2[i]+89 else 0
				Image.create_from_data(1280,720,false,Image.FORMAT_L8,a1).save_png(base+"_"+kind+".png")
				for n in old:n.material_override=old[n]
			for o in visible:o.visible=true
		Engine.time_scale=olds
		t.tree.paused=oldp
		t.check(hero.global_position.distance_to(at)<0.02,"좌표 "+id)
