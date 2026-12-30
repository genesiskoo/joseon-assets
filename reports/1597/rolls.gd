extends SceneTree
func _initialize():
	var store={}
	var m=FieldGen.FieldMap.new(3,3)
	for id in AreaDb.ids():
		var a=AreaDb.get_def(id)
		if a.is_town(): continue
		for f in (range(1,a.floors+1) if a.is_dungeon() else [0]):
			var fd=a.dungeon.floor_def(f) if f else a.field
			var key=str(id)+"_"+str(f)
			store[key]={}
			for sd in range(1,161):
				var base=hash([sd,f]) if a.seed_legacy else hash([sd,str(id),f])
				var h=hash([base,"roster",1])
				var choices=[]
				if f:
					choices.append_array(fd.roster(h,a.id if fd.boss!=null else &"").ids())
				else:
					choices.append_array(fd.roster(h).ids())
					if fd.has_back_roster():choices.append_array(fd.roster(hash([base,"roster_back",1]),true).ids())
					m.seed_used=base
					for i in fd.zone_rosters.size():choices.append_array(FieldGen._zone_roster(m,fd,i,1).ids())
				store[key][str(sd)]=choices
	var out=FileAccess.open("C:/workspace/joseon-assets/reports/1597/rolls.json",FileAccess.WRITE)
	out.store_string(JSON.stringify(store))
	out.close()
	print("ROLLS ",store.size())
	quit()
