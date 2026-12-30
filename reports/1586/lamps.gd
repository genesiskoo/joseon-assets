extends SceneTree
func _init():
	await process_frame
	var scan=load("res://tools/map_viewer_scan.gd")
	var problems=0
	var total=0
	for s in [1,23,47,101,317,593,7,11,53,89]:
		for f in [1,2]:
			var lvl=scan.build(&"hyeongung",f,s)
			root.add_child(lvl)
			var lamps=lvl.get_node_or_null("Geometry/TombLamps")
			if !lamps:
				print("MISSING ",f," ",s)
				lvl.free()
				continue
			var props=lvl.get_node_or_null("Geometry/DungeonLife")
			for tr in lamps.get_meta(load("res://world/field_builder.gd").XFORMS_META,[]):
				total+=1
				var p=tr.origin
				var blocked=not lvl.is_cell_walkable(lvl.map.world_to_cell(p+tr.basis.z.normalized()*.30))
				for name in ["LootProps","Geometry/DungeonLife"]:
					var r=lvl.get_node_or_null(name)
					if r==null:continue
					for a in r.get_children():
						if a is Node3D and a.position.distance_to(p)<.63:
							print("NEAR ",s," ",f," ",a.name," ",a.position.distance_to(p)," ",blocked)
							problems+=1
			lvl.free()
	print("LAMPS ",total," NEAR ",problems)
	quit()
