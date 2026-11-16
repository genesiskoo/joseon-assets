extends SceneTree
# 읽기 전용: 임포트된 GLB 메시의 자동 LOD 단계(삼각형 수 · 오차 길이)를 찍는다.
func _initialize() -> void:
	var names := ["shrine_tree", "dangsan_zelkova", "sansingak", "munru", "maaebul", "ruined_hut", "iljumun", "temple_ruin", "bent_pine", "jangdokdae", "woodpile", "mossy_boulder", "cairn", "sotdae", "scarecrow", "lantern_post", "pine_straight", "boulders_a", "hand_cart"]
	var out := []
	for n in names:
		var ps := load("res://assets/models/props/%s.glb" % n) as PackedScene
		if ps == null:
			out.append(n + "|null")
			continue
		var root := ps.instantiate()
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			var mesh: Mesh = (mi as MeshInstance3D).mesh
			for si in mesh.get_surface_count():
				var d: Dictionary = RenderingServer.mesh_get_surface(mesh.get_rid(), si)
				var lods: Array = d.get("lods", [])
				var parts := []
				for l in lods:
					parts.append("%.4f:%d" % [float(l["edge_length"]), (l["index_data"] as PackedByteArray).size() / (2 if int(d["vertex_count"]) <= 65535 else 4) / 3])
				var idx: PackedByteArray = d.get("index_data", PackedByteArray())
				out.append("%s|surf%d|verts %d|tris %d|lods %d|%s" % [n, si, int(d["vertex_count"]), idx.size() / (2 if int(d["vertex_count"]) <= 65535 else 4) / 3, lods.size(), " ".join(parts)])
		root.free()
	# 들판 구운 메시(PropMeshes)엔 LOD가 남나
	var PM = load("res://world/prop_meshes.gd")
	for kind in [&"pine", &"rock_b", &"dead_tree", &"fort_wall"]:
		var mesh: Mesh = PM.get_mesh(kind)
		var d: Dictionary = RenderingServer.mesh_get_surface(mesh.get_rid(), 0)
		out.append("PropMeshes:%s|lods %d" % [kind, (d.get("lods", []) as Array).size()])
	out.append("lod_threshold=%s" % str(ProjectSettings.get_setting("rendering/mesh_lod/lod_change/threshold_pixels")))
	out.append("aniso=%s msaa3d=%s ssaa=%s taa=%s scaling=%s mipbias=%s renderer=%s" % [str(ProjectSettings.get_setting("rendering/textures/default_filters/anisotropic_filtering_level")), str(ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")), str(ProjectSettings.get_setting("rendering/anti_aliasing/quality/screen_space_aa")), str(ProjectSettings.get_setting("rendering/anti_aliasing/quality/use_taa")), str(ProjectSettings.get_setting("rendering/scaling_3d/scale")), str(ProjectSettings.get_setting("rendering/textures/default_filters/texture_mipmap_bias")), str(ProjectSettings.get_setting("rendering/renderer/rendering_method"))])
	out.append("shadow: dir_size=%s soft=%s 16bit=%s pos_size=%s" % [str(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size")), str(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality")), str(ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/16_bits")), str(ProjectSettings.get_setting("rendering/lights_and_shadows/positional_shadow/atlas_size"))])
	var f := FileAccess.open(OS.get_environment("AUDIT_OUT"), FileAccess.WRITE)
	f.store_string("\n".join(out))
	f.close()
	quit()
