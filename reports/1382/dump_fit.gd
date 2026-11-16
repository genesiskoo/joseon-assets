extends SceneTree
# 읽기 전용: PropMeshes 종류마다 게임 메시 상자·삼각형 수를 찍는다.
func _initialize() -> void:
	var PM = load("res://world/prop_meshes.gd")
	var out := []
	for kind in PM.MODELS.keys():
		var row: Array = PM.MODELS[kind]
		var mesh: Mesh = PM.get_mesh(kind)
		if mesh == null:
			out.append("%s|%s|%s|null" % [kind, row[0], row[1]])
			continue
		var bb: AABB = mesh.get_aabb()
		var tris := 0
		for si in mesh.get_surface_count():
			var arr := mesh.surface_get_arrays(si)
			var idx = arr[Mesh.ARRAY_INDEX]
			if idx != null and idx.size() > 0:
				tris += idx.size() / 3
			else:
				tris += (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3
		var mat = mesh.surface_get_material(0)
		var mname := ""
		if mat != null:
			mname = mat.get_class()
			if mat is ShaderMaterial and (mat as ShaderMaterial).shader != null:
				mname += ":" + (mat as ShaderMaterial).shader.resource_path.get_file()
		out.append("%s|%s|%s|%.3f,%.3f,%.3f|%d|%d|%s" % [kind, row[0], row[1], bb.size.x, bb.size.y, bb.size.z, tris, mesh.get_surface_count(), mname])
	var f := FileAccess.open(OS.get_environment("AUDIT_OUT"), FileAccess.WRITE)
	f.store_string("\n".join(out))
	f.close()
	quit()
