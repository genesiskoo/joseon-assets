extends "res://tools/skin_stretch_probe.gd"
const DT=1./60.
var dst:=""
var results:=[]
var proc:=[]
var contacts:=[]
func _initialize() -> void:
	for opt in OS.get_cmdline_user_args():
		if opt.begins_with("--dir="):dst=opt.trim_prefix("--dir=")
	call_deferred("check_real")
func _process(_d:float) -> bool:
	return false
func readpose(sk:Skeleton3D) -> Array:
	var p:=[]
	for i in sk.get_bone_count():
		p.append([sk.get_bone_pose_rotation(i),sk.global_transform*sk.get_bone_global_pose(i).origin])
	return p
func advance_info(sk:Skeleton3D,ap:AnimationPlayer,t:float) -> Dictionary:
	var a:=readpose(sk)
	var old:=ap.current_animation_position
	ap.advance(t)
	var b:=readpose(sk)
	var max_a:=0.
	var max_d:=0.
	var ba:=""
	var bd:=""
	for j in sk.get_bone_count():
		var rot:float=rad_to_deg(a[j][0].angle_to(b[j][0]))
		var dist:float=a[j][1].distance_to(b[j][1])*100.
		if rot>max_a:
			max_a=rot
			ba=sk.get_bone_name(j)
		if dist>max_d:
			max_d=dist
			bd=sk.get_bone_name(j)
	return {"start":old,"end":ap.current_animation_position,"angle":max_a,"distance":max_d,"bone":ba,"point":bd}
func surface(sk:Skeleton3D,ap:AnimationPlayer,clip:String,impact:float,part:String) -> Dictionary:
	var skin:=_setup(sk)
	var owner_id:=sk.find_bone(part)
	var pts:=[]
	for i in skin.verts.size():
		if skin.owner[i]==owner_id:pts.append(skin.verts[i])
	ap.stop()
	ap.play(clip,0.)
	ap.seek(impact,true)
	var trace:=[]
	for j in 25:
		if j>0:ap.advance(1./240.)
		var low:=INF
		for v in pts:
			var sum:=Vector3.ZERO
			var wt:=0.
			for pair in v.w:
				sum+=((sk.get_bone_global_pose(pair[0])*(pair[2] as Transform3D))*(v.p0 as Vector3))*float(pair[1])
				wt+=pair[1]
			low=minf(low,(sk.global_transform*(sum/wt)).y)
		trace.append(low*100.)
	return {"bone":part,"clip":clip,"impact":impact,"height_cm":trace,"points":pts.size()}
func check_real() -> void:
	var arr:=DirAccess.get_files_at("res://data/models")
	arr.sort()
	for nm in arr:
		if not nm.ends_with(".tres") or nm.begins_with("tilekit_"):continue
		var d:=load("res://data/models/"+nm) as ModelDef
		var ps:=ResourceLoader.load(d.scene_path,"",ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
		var v:=ActorVisual.new()
		get_root().add_child(v)
		var body:=ps.instantiate() as Node3D
		v.apply_node(body,d)
		var sk:=ActorVisual._first_skeleton(v) as Skeleton3D
		var ap:=v.find_child("AnimationPlayer",true,false) as AnimationPlayer
		if not sk or not ap or v.clip_names().is_empty():
			var ys:=[]
			var rotations:=[]
			for t in 181:
				v.clock=t*DT
				v.set_moving(t>=60,1.2 if t>=60 else 0.)
				v._process(DT)
				ys.append(body.position.y)
				rotations.append(body.rotation.x)
			proc.append({"model":d.id,"swing_cm":100.*(ys.max()-ys.min()),"tilt_deg":rad_to_deg(rotations.max()-rotations.min()),"segment":d.segment_scene!=""})
		else:
			ap.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			ap.speed_scale=1.0
			for c in v.clip_names():
				var a:=ap.get_animation(c)
				if a.loop_mode==Animation.LOOP_NONE:continue
				ap.stop()
				ap.play(c,0.)
				var offset:=maxf(0.,(ceili(a.length*60.-0.0001)-2)*DT)
				ap.seek(offset,true)
				var steps:=[]
				for t in 4:steps.append(advance_info(sk,ap,DT))
				var cross:=-1
				for t in 4:
					if steps[t].end<steps[t].start:cross=t
				results.append({"model":nm.get_basename(),"clip":c,"ticks":steps,"cross":cross})
			if d.id=="dueoksini":
				contacts.append(surface(sk,ap,"slam",v.impact_frac("slam")*v.clip_length_of("slam"),"RightHand"))
				contacts.append(surface(sk,ap,"attack",v.impact_frac("attack")*v.clip_length_of("attack"),"LeftHand"))
		v.free()
	var f:=FileAccess.open(dst+"/data/live.json",FileAccess.WRITE)
	f.store_string(JSON.stringify({"loops":results,"code":proc,"contacts":contacts},"",true,true))
	f.close()
	print("LIVE ",results.size()," code ",proc.size()," contacts ",contacts.size())
	quit(0)
