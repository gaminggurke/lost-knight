extends SceneTree
# Berechnet das Laufnetz einmalig und behaelt nur, was vom Start aus erreichbar ist
func _initialize():
	var karte: Node3D = load("res://modelle/karte.glb").instantiate()
	root.add_child(karte)
	load("res://obergeschoss.gd").bauen(karte)
	await process_frame
	var q := NavigationMeshSourceGeometryData3D.new()
	var n := 0
	for m: MeshInstance3D in karte.find_children("*", "MeshInstance3D", true, false):
		var f := m.mesh.get_faces()
		n += f.size()
		q.add_faces(f, m.global_transform)
	print("PUNKTE ", n)
	var nm := NavigationMesh.new()
	nm.cell_size = 0.12
	nm.cell_height = 0.08
	nm.agent_radius = 0.36
	nm.agent_height = 1.76
	nm.agent_max_climb = 0.40
	nm.agent_max_slope = 42.0
	nm.edge_max_length = 6.0
	NavigationServer3D.bake_from_source_geometry_data(nm, q)
	var v := nm.get_vertices()
	var kanten := {}
	for i in nm.get_polygon_count():
		var p := nm.get_polygon(i)
		for k in p.size():
			var a: int = p[k]; var b: int = p[(k + 1) % p.size()]
			var key := Vector2i(mini(a, b), maxi(a, b))
			if not kanten.has(key): kanten[key] = []
			kanten[key].append(i)
	var nb := {}
	for key in kanten:
		for a in kanten[key]:
			for b in kanten[key]:
				if a != b:
					if not nb.has(a): nb[a] = []
					nb[a].append(b)
	var gesehen := {}
	var gruppen := []
	for i in nm.get_polygon_count():
		if gesehen.has(i): continue
		var g := [i]; gesehen[i] = true
		var k := 0
		while k < g.size():
			for b in nb.get(g[k], []):
				if not gesehen.has(b): gesehen[b] = true; g.append(b)
			k += 1
		gruppen.append(g)
	var best := []; var bd := 1e9; var oben := []; var od := 1e9
	for g in gruppen:
		var box := AABB(v[nm.get_polygon(g[0])[0]], Vector3.ZERO); var d := 1e9
		for i in g:
			var c := Vector3.ZERO
			for x in nm.get_polygon(i): box = box.expand(v[x]); c += v[x]; d = minf(d, v[x].distance_to(Vector3(0, 0, 0)))
			c /= nm.get_polygon(i).size(); if g.size() > 5 and c.distance_to(Vector3(14, 16.8, 18)) < od and absf(c.y - 16.8) < 0.5: od = c.distance_to(Vector3(14, 16.8, 18)); oben = g
		if g.size() > 5: print("GRUPPE ", g.size(), " ", box.position.snapped(Vector3.ONE*.1), " bis ", box.end.snapped(Vector3.ONE*.1), " abstand ", snappedf(d, .1))
		if d < bd and g.size() > 5: bd = d; best = g
	var neu := NavigationMesh.new()
	for e in ["cell_size", "cell_height", "agent_radius", "agent_height", "agent_max_climb"]: neu.set(e, nm.get(e))
	neu.set_vertices(v)
	var tri := []
	print("OBEN ", oben.size(), " ", od)
	for i in best + (oben if oben != best else []):
		neu.add_polygon(nm.get_polygon(i))
		var p := nm.get_polygon(i)
		tri.append(Array(p).map(func(x): return [v[x].x, v[x].y, v[x].z]))
	ResourceSaver.save(neu, "res://modelle/laufnetz.res")
	FileAccess.open("user://netz.json", FileAccess.WRITE).store_string(JSON.stringify(tri))
	print("POLYGONE ", best.size(), " ", OS.get_user_data_dir())
	quit()