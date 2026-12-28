extends SceneTree
var dst:=""
var one:=""
var vp:SubViewport
var cam:Camera3D
const W=320

func _initialize() -> void:
	for opt in OS.get_cmdline_user_args():
		if opt.begins_with("--dir="):dst=opt.trim_prefix("--dir=")
		if opt.begins_with("--only="):one=opt.trim_prefix("--only=")
	call_deferred("shoot")

func shoot() -> void:
	var input:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(dst+"/data/storyboard.json"))
	vp=SubViewport.new()
	vp.size=Vector2i(W,W)
	vp.own_world_3d=true
	vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	vp.msaa_3d=Viewport.MSAA_2X
	get_root().add_child(vp)
	cam=Camera3D.new()
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(cam)
	cam.current=true
	var env:=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("353a41")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color(0.72,0.74,0.82)
	env.ambient_light_energy=0.85
	cam.environment=env
	var sun:=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-45,-32,0)
	sun.light_energy=1.35
	sun.shadow_enabled=true
	vp.add_child(sun)
	var rim:=DirectionalLight3D.new()
	rim.rotation_degrees=Vector3(-20,140,0)
	rim.light_energy=0.65
	vp.add_child(rim)
	var floor_mesh:=MeshInstance3D.new()
	var plane:=PlaneMesh.new()
	plane.size=Vector2(100,100)
	floor_mesh.mesh=plane
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color("797573")
	mat.roughness=1
	plane.material=mat
	vp.add_child(floor_mesh)
	var total:=0
	for id:String in input.keys():
		if one!="" and not one.split(",").has(id):continue
		var d:=load("res://data/models/"+id+".tres") as ModelDef
		var ps:=ResourceLoader.load(d.scene_path,"",ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
		var av:=ActorVisual.new()
		vp.add_child(av)
		av.apply_node(ps.instantiate() as Node3D,d)
		av.set_process(false)
		av.set_physics_process(false)
		for clip:String in input[id]:
			var row:Dictionary=input[id][clip]
			var file:=dst+"/shots/"+id+"__"+clip+".jpg"
			if FileAccess.file_exists(file) and one=="":continue
			var strip:=Image.create_empty(W*5,W,false,Image.FORMAT_RGB8)
			var ctr:=vec(row.center)
			cam.size=row.size
			cam.look_at_from_position(ctr+vec(row.direction)*16.,ctr,Vector3.UP)
			for i in row.times.size():
				av.pose_at(clip,float(row.times[i]))
				await process_frame
				await RenderingServer.frame_post_draw
				var img:=vp.get_texture().get_image()
				if img==null or img.is_empty():
					print("NO_RENDER ",id,clip)
					quit(2)
					return
				img.convert(Image.FORMAT_RGB8)
				strip.blit_rect(img,Rect2i(0,0,W,W),Vector2i(i*W,0))
			if strip.save_jpg(file,0.91)!=OK:
				print("WRITE_FAIL ",file)
				quit(3)
				return
			total+=1
		av.free()
		print("MODEL ",id," ",total)
	vp.queue_free()
	await process_frame
	print("SHEETS ",total)
	quit(0)

func vec(a:Array) -> Vector3:
	return Vector3(a[0],a[1],a[2])
