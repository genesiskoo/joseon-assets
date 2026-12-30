extends E2eScenario
const D = "C:/workspace/joseon-assets/reports/1597/"
const STAGE = preload("res://world/tale/tale_stage.gd")
var mode = OS.get_environment("ART1597")
var plan = {}
var seen = {}
var db = {}
var lvl
var hero
var seed_now
var key
var definition
var output
var roster = {}
var shot_count = 0

func timeout_sec() -> float:
	return 6000.0
func area_title_on() -> bool:
	return false
func logrow(row):
	output.store_line(JSON.stringify(row))
	output.flush()

func role(e, kind, detail=""):
	if e == null: return
	var src = [e.model] if e.model else []
	for variant in e.model_variants:
		if variant != null: src.append(variant)
	var mods = {}
	for m in src: mods[str(m.id)]=m.scene_path.get_file().get_basename()
	if not roster.has(e.id):
		roster[e.id]={"name":e.display_name,"src":e.resource_path,"model":mods,"elite":e.elite_ok,"kin":str(e.boss_kin),"role":str(e.role),"how":[]}
	roster[e.id].how.append([kind,detail])
	if not e.named_minions.is_empty():
		var children = {}
		for m in e.named_minions: children[m]=children.get(m,0)+1
		for m in children: role(m,"수하",e.id+" ×"+str(children[m]))

func table(area,f):
	roster={}
	if area.is_town(): return
	var fd = area.dungeon.floor_def(f) if f else area.field
	var boss_floor = f>0 and fd.boss!=null
	var i = 0
	for e in fd.enemies:
		var kind="파수 후보" if boss_floor else ("편성 고정" if fd.roster_fixed.has(e.id) else "무리 후보")
		if e.role!=&"": kind="역할"
		role(e,kind,str(fd.enemy_weights[i]) if i<fd.enemy_weights.size() else "")
		i+=1
	if f:
		role(fd.boss,"보스")
		role(fd.named,"네임드")
		if fd.cell_pack: role(fd.cell_pack,"감방 무리")
	else:
		for sp in fd.named:
			if sp.def:
				role(sp.def,"의뢰" if sp.requires_quest!=&"" else "네임드",str(sp.requires_quest))
				if sp.requires_quest!=&"": Quest.accept(GameState.flags,str(sp.requires_quest))
		for q in Quest.tales_in(area.id):
			if not q.tale_foe: continue
			role(q.tale_foe,"설화",q.id)
			var wave = {}
			for line in q.tale_waves:
				for part in line.split(","): wave[part.strip_edges().split("*")[0]]=1
			for eid in wave: role(load("res://data/enemies/"+eid+".tres"),"설화 무리",q.id)
func run():
	await t.close_all()
	hero=t.player()
	GameState.set_class(&"doho")
	hero.combat.invuln_left=6500.0
	t.main.get_node("HUD").visible=false
	t.main.hud_label.visible=false
	NpcIdleLife.armed=false
	output=FileAccess.open(D+mode+".jsonl",FileAccess.WRITE)
	if mode!="survey": plan=JSON.parse_string(FileAccess.get_file_as_string(D+mode+".json"))
	for id in AreaDb.ids():
		definition=AreaDb.get_def(id)
		for f in (range(1,definition.floors+1) if definition.is_dungeon() else [0]):
			key=str(id)+"_"+str(f)
			if mode!="survey" and not plan.has(key): continue
			table(definition,f)
			logrow({"map":key,"area":str(id),"n":f,"label":definition.label(f),"title":definition.display_name,"roster":roster})
			seen={}
			var seeds = [1,23] if mode=="survey" else plan[key][0]
			for sd in seeds:
				if mode=="again" and seen.size()>=plan[key][1].size(): break
				seed_now=int(sd)
				GameState.run_seed=seed_now
				t.main.load_area(id,f,Level.SpawnHint.DEFAULT)
				lvl=t.level()
				var actors=freeze()
				await t.frames(6)
				print("ROOM ",key," ",sd," ",actors.keys())
				logrow({"population":key,"seed":seed_now,"actors":counts(actors)})
				if definition.is_town():
					await photograph(null,"town","거점")
					break
				await collect(actors,"배치")
				if f==0 and seed_now==1:
					for stage in lvl.find_children("*","Node3D",true,false):
						if not (stage is STAGE): continue
						stage.set_physics_process(false)
						var q=stage.def
						if q.tale_foe==null: continue
						var at=stage.spot(q.tale_foe_offset)
						if q.tale_form=="search": at=stage.spot(q.tale_points[-1]+Vector2i(2,2))
						if q.tale_form=="vigil":
							var post=stage.spot(q.tale_guard_offset)
							at=lvl.walkable_point(post+Vector3(q.tale_foe_offset.x,0,q.tale_foe_offset.y))
						if not stage.named_up: stage.spawn_named(at,false)
					var extra=freeze()
					await t.frames(5)
					await collect(extra,"설화 재현")
			var missing=[]
			for eid in roster:
				if not seen.has(eid): missing.append(eid)
			print("DONE ",key," ",shot_count," unseen=",missing)
	output.close()
	t.check(shot_count>0,"사진 총 "+str(shot_count))
func freeze():
	var actors={}
	for e in lvl.find_children("*","Enemy",true,false):
		if not e.def: continue
		e.set_physics_process(false)
		if "_intro_sent" in e: e._intro_sent=true
		if e.is_lurking(): e.surface()
		if not actors.has(e.def.id): actors[e.def.id]=[]
		actors[e.def.id].append(e)
	return actors
func counts(actors):
	var result={}
	for eid in actors:
		var ranks={}
		for a in actors[eid]:
			var r=str(a.rank)
			ranks[r]=ranks.get(r,0)+1
		result[eid]=ranks
	return result
func collect(actors,kind):
	for eid in actors:
		if seen.has(eid): continue
		if mode!="survey" and not plan[key][1].has(eid): continue
		var people=actors[eid]
		var best=null
		var high=-9999.0
		for e in people:
			if not e.is_visible_in_tree(): continue
			var score=0.0
			if e.rank>0:score+=0.65
			var pos=e.global_position
			for a in people:
				if a==e: continue
				var dist=pos.distance_to(a.global_position)
				if dist<4.8: score+=0.27
				if dist<1.1: score-=0.91
			for p in [Vector3(1,0,1),Vector3(2,0,2),Vector3(1,0,0),Vector3(0,0,1),Vector3(2,0,1),Vector3(1,0,2),Vector3(2,0,0),Vector3(0,0,2)]:
				if lvl.map.is_walkable(Level.world_to_cell(pos+p)):score+=0.45
			if score>high:
				high=score
				best=e
		if best!=null: await photograph(best,eid,kind)
func v3(p):
	return [p.x,p.y,p.z]
func photograph(e,eid,kind):
	var stem=key+"_"+str(seed_now)+"_"+eid+("_b" if mode=="again" else "")
	var cam=t.camera()
	var orig=cam.size
	var goal=hero.global_position
	if e:
		goal=e.global_position
		var offset=Vector3(2,0,-1)
		if mode=="again":offset=Vector3(-1,0,2)
		var walk=lvl.nearest_walkable(Level.world_to_cell(goal+offset),8)
		if mode=="again":
			for off in [Vector3(-1,0,2),Vector3(-2,0,1),Vector3(2,0,0),Vector3(-2,0,0),Vector3(0,0,2),Vector3(0,0,-2),Vector3(1,0,-2),Vector3(2,0,-1),Vector3(3,0,0),Vector3(-3,0,0),Vector3(0,0,3),Vector3(0,0,-3)]:
				var point=Level.world_to_cell(goal+off)
				if lvl.map.is_walkable(point):
					walk=[true,point]
					break
		if walk[0]:
			hero.stop_moving()
			hero.teleport_to(Level.cell_to_world(walk[1]))
	cam.snap_to_target()
	await t.frames(7)
	cam.snap_to_target()
	var zoom=8.0 if e and not e is Boss else 11.0
	cam.size=zoom
	var oldp=t.tree.paused
	t.tree.paused=true
	var oldt=Engine.time_scale
	Engine.time_scale=0
	for lbl in lvl.find_children("*","Label3D",true,false): lbl.visible=false
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var px=cam.unproject_position(goal+Vector3.UP*(0.85 if e else 0))
	var vis=e.get_node_or_null("Visual") if e else null
	var pic=t.tree.root.get_viewport().get_texture().get_image()
	t.check(pic.get_width()==1280 and pic.get_height()==720,"화면 "+stem)
	t.check(pic.save_jpg(D+"img/"+stem+".jpg",0.91)==OK,"사진 "+stem)
	logrow({"shot":stem,"mapkey":key,"seed":seed_now,"id":eid,"kind":kind,"rank":int(e.rank) if e else -1,"loc":v3(goal),"player":v3(hero.global_position),"center":[roundi(px.x),roundi(px.y)],"zoom":zoom,"model":vis.model.id if vis and vis.model else "","loaded":vis.is_model_loaded() if vis and vis.model else false})
	shot_count+=1
	seen[eid]=true
	cam.size=orig
	Engine.time_scale=oldt
	t.tree.paused=oldp