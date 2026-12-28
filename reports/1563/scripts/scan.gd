extends "res://tools/skin_stretch_probe.gd"
## #1563 apply_node와 pose_at을 사용해 실제 게임의 클립/표면을 보존한다.
const Census = preload("res://tools/enemy_anim_audit.gd")
var output := ""
var only := ""
var all := {}

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--dir="): output=a.trim_prefix("--dir=")
		if a.begins_with("--only="): only=a.trim_prefix("--only=")
	call_deferred("_collect")

func _process(_delta:float) -> bool:
	return false

func save_json(file:String, obj:Variant) -> void:
	var f := FileAccess.open(output+"/data/"+file,FileAccess.WRITE)
	f.store_string(JSON.stringify(obj,"",true,true))
	f.close()

func _collect() -> void:
	if output.is_empty():
		quit(2)
		return
	var files := DirAccess.get_files_at("res://data/models")
	files.sort()
	for file in files:
		if not file.ends_with(".tres") or file.begins_with("tilekit_"): continue
		var id := file.get_basename()
		if only != "" and not only.split(",").has(id): continue
		var d := load("res://data/models/"+file) as ModelDef
		if not d: continue
		var rec := gather(id,d)
		all[id]=rec
		save_json(id+".model.json",rec)
		print("SCAN ", id, " clips=",rec.get("clips",{}).size()," points=",rec.get("nv",0)," issues=",rec.get("problems",[]))
	var enemies := []
	for en in DirAccess.get_files_at("res://data/enemies"):
		if not en.ends_with(".tres"):continue
		var e := load("res://data/enemies/"+en) as EnemyDef
		if e==null:continue
		var paths := []
		if e.model: paths.append(e.model.resource_path.get_file().get_basename())
		for m in e.model_variants:
			if m and not paths.has(m.resource_path.get_file().get_basename()): paths.append(m.resource_path.get_file().get_basename())
		enemies.append({"enemy":e.id,"size":e.size_mult,"models":paths,"speed":e.move_speed,"windup":e.windup})
	if only=="": save_json("enemy_values.json",enemies)
	print("ALL_MODELS ",all.size())
	quit(0)

func put_mat(a:PackedVector3Array,x:Transform3D) -> void:
	a.append(x.basis.x)
	a.append(x.basis.y)
	a.append(x.basis.z)
	a.append(x.origin)

func gather(id:String,d:ModelDef) -> Dictionary:
	var errors := []
	var rec := {"id":d.id,"key":id,"path":d.scene_path,"height":d.target_height,"scale":d.scale,"offset":d.y_offset,"hover":d.hover_amp,"static":d.static_mesh,"walk":d.walk_speed,"run":d.run_speed,"run_at":d.run_threshold_at(1.0),"fit":d.attack_fit,"range":[d.attack_fit_range.x,d.attack_fit_range.y],"layers":Census.code_layers(d),"clips":{},"mapping":{},"problems":errors}
	var ps := ResourceLoader.load(d.scene_path,"",ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	if not ps:
		errors.append("scene_missing")
		return rec
	var v := ActorVisual.new()
	get_root().add_child(v)
	v.apply_node(ps.instantiate() as Node3D,d)
	for k in ["idle","walk","run","attack","hit","die"]: rec.mapping[k]=v.clip_for(k)
	rec["attacks"]=Array(v._attack_clips)
	rec["chain"]=Array(d.attack_chain)
	rec["spring"]=Array(d.spring_roots)
	var sk := ActorVisual._first_skeleton(v) as Skeleton3D
	var ap := v.find_child("AnimationPlayer",true,false) as AnimationPlayer
	if not sk or not ap or v.clip_names().is_empty():
		if not d.static_mesh or rec.layers.is_empty():errors.append("no_animation")
		v.free()
		return rec
	var count := sk.get_bone_count()
	var names := []
	var parents := []
	for b in count:
		names.append(String(sk.get_bone_name(b)))
		parents.append(sk.get_bone_parent(b))
	rec["names"]=names
	rec["parents"]=parents
	rec["weapon"]=d.weapon_scene
	rec["hand"]=d.weapon_bone
	rec["weapon_mounted"]=v.weapon_node()!=null and v.weapon_node().is_inside_tree()
	if d.weapon_scene!="" and (sk.find_bone(d.weapon_bone)<0 or not rec.weapon_mounted):errors.append("missing_socket")
	var skin := _setup(sk)
	rec["nv"]=skin.verts.size()
	rec["ne"]=skin.edges.size()/2
	if skin.verts.is_empty() or skin.edges.is_empty():errors.append("no_skin")
	var file := FileAccess.open(output+"/data/"+id+".bin",FileAccess.WRITE)
	var xyz := PackedVector3Array()
	var links := PackedFloat32Array()
	var binds := PackedVector3Array()
	var indices := {}
	var bones := []
	var zero := 0
	for i in skin.verts.size():
		var p:Dictionary=skin.verts[i]
		xyz.append(p.p0)
		if p.w.is_empty():zero+=1
		for pair in p.w:
			var key:Array=[pair[0],pair[2]]
			if not indices.has(key):
				indices[key]=bones.size()
				bones.append(pair[0])
				put_mat(binds,pair[2])
			links.append(i)
			links.append(indices[key])
			links.append(pair[1])
	rec["unweighted"]=zero
	rec["link_count"]=links.size()/3
	rec["bind_bones"]=bones
	file.store_buffer(xyz.to_byte_array())
	file.store_buffer(skin.edges.to_byte_array())
	file.store_buffer(skin.owner.to_byte_array())
	file.store_buffer(links.to_byte_array())
	file.store_buffer(binds.to_byte_array())
	var world := PackedVector3Array()
	put_mat(world,sk.global_transform)
	file.store_buffer(world.to_byte_array())
	var root := ap.get_node(ap.root_node)
	for clip in v.clip_names():
		var anim := ap.get_animation(clip)
		var dur := anim.length
		var n := maxi(1,ceili(dur*60.0-0.0001))
		var impact := v.impact_frac(clip)
		var is_hit:bool=clip in v._attack_clips or d.attack_impact.has(clip) or clip=="slam"
		var loops := anim.loop_mode!=Animation.LOOP_NONE
		var ts := PackedFloat64Array()
		for ix in (n if loops else n+1):ts.append(minf(dur,float(ix)/60.0))
		var uniform:=ts.size()
		if is_hit:
			ts.append(impact*dur)
			if id in ["dueoksini","yacha"] and clip in ["attack","slam"]:
				for j in range(1,25): ts.append(minf(dur,impact*dur+float(j)/240.0))
		var bad := []
		var keys := 0
		var emptytracks := 0
		for ti in anim.get_track_count():
			var np := anim.track_get_path(ti)
			var target := root.get_node_or_null(NodePath(np.get_concatenated_names()))
			var kc := anim.track_get_key_count(ti)
			keys+=kc
			if kc==0: emptytracks+=1
			if target==null or (target is Skeleton3D and np.get_subname_count()>0 and (target as Skeleton3D).find_bone(np.get_subname(0))<0):
				bad.append(str(np))
		var poses := PackedVector3Array()
		var invalid := false
		for time in ts:
			v.pose_at(clip,time)
			for b in count:
				var x := sk.get_bone_global_pose(b)
				if not x.is_finite():invalid=true
				put_mat(poses,x)
		rec.clips[clip]={"length":dur,"loop":loops,"impact":impact if is_hit else null,"samples":ts.size(),"uniform":uniform,"tracks":anim.get_track_count(),"keys":keys,"empty_tracks":emptytracks,"bad_targets":bad,"invalid":invalid,"source":d.clip_files.get(clip,""),"offset":file.get_position()}
		file.store_buffer(poses.to_byte_array())
	file.close()
	v.free()
	return rec
