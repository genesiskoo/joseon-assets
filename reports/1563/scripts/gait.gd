extends SceneTree
## #1563 직선 전진. 모델별 재생 배율·동작은 ActorVisual이 고른다.
const Census = preload("res://tools/enemy_anim_audit.gd")
const STEP := 1.0 / 60.0
const OUT := "C:/workspace/joseon-assets/reports/1563/raw/gait_samples.jsonl"

func _initialize() -> void:
	_collect.call_deferred()

func _collect() -> void:
	var f := FileAccess.open(OUT, FileAccess.WRITE)
	if f == null:
		quit(2)
		return
	var total := 0
	for en in DirAccess.get_files_at("res://data/enemies"):
		if not en.ends_with(".tres"): continue
		var e := load("res://data/enemies/"+en) as EnemyDef
		if not e: continue
		var models := [e.model]
		models.append_array(e.model_variants)
		models.append_array(Census.script_bodies(e.id))
		var seen := {}
		for model in models:
			var m := model as ModelDef
			if not m or m.static_mesh or m.hover_amp > 0.0 or m.id == "boss_gumiho": continue
			if seen.has(m.resource_path): continue
			seen[m.resource_path] = true
			var ps := ResourceLoader.load(m.scene_path, "", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
			var v := ActorVisual.new()
			get_root().add_child(v)
			v.apply_node(ps.instantiate() as Node3D, m)
			v.scale = Vector3.ONE * e.size_mult
			var sk := ActorVisual._first_skeleton(v) as Skeleton3D
			var ap := v.find_child("AnimationPlayer",true,false) as AnimationPlayer
			var bones := {}
			if sk and ap:
				for b in sk.get_bone_count():
					var n := String(sk.get_bone_name(b))
					if n.to_lower().ends_with("foot") or n.to_lower().ends_with("toebase"):
						bones[n] = b
			if bones.size() > 0:
				ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
				for mode in ["walk","chase"]:
					var speed:float = e.move_speed if mode == "chase" else 1.2
					var poses := {}
					for n in bones: poses[n] = []
					v.position = Vector3.ZERO
					v.rotation.y = 0.0
					for k in 361:
						v.position.z = k * speed * STEP
						v.set_moving(true, speed)
						ap.advance(STEP)
						for n in bones:
							var p := sk.global_transform * _pose(sk, int(bones[n])).origin
							poses[n].append([p.x,p.y,p.z])
					var clip := String(ap.current_animation)
					var natural := m.run_speed if clip == v.clip_for("run") else m.walk_speed
					var rec := {"enemy":e.id,"model":m.id,"mode":mode,"size":v.body_size(),"speed":speed,"threshold":m.run_threshold_at(v.body_size()),"clip":clip,"clip_file":m.clip_files.has(clip),"rate":ap.speed_scale,"natural":natural,"hz":60,"points":poses}
					f.store_line(JSON.stringify(rec,"",true,true))
					print("GAIT ",e.id," ",m.id," ",mode," ",clip," ",ap.speed_scale)
					total += 1
			else:
				print("NO_FOOT ",e.id," ",m.id)
			v.free()
	f.close()
	print("GAIT_DONE ",total)
	quit(0)

static func _pose(sk:Skeleton3D,b:int) -> Transform3D:
	var xf := Transform3D()
	while b >= 0:
		xf = Transform3D(Basis(sk.get_bone_pose_rotation(b)).scaled(sk.get_bone_pose_scale(b)),sk.get_bone_pose_position(b)) * xf
		b = sk.get_bone_parent(b)
	return xf
