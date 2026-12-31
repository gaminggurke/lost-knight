extends SceneTree
# Berechnet das Laufnetz fuer Whitechapel (Strasse) und behaelt nur, was vom Start aus erreichbar ist
const OHNE := ["baum-arbre", "Leaves", "3td_Africa", "zeppelin", "aussenboden"]
const START := Vector3(8, 0, 46)
const HERZEN := [Vector3(8, 0, 60), Vector3(8, 0, 33), Vector3(20, 0, 50), Vector3(8, 0, 18)]

func _initialize():
	var karte: Node3D = load("res://modelle/karte2/karte2.gltf").instantiate()
	root.add_child(karte)
	await process_frame
	await process_frame
	var q := NavigationMeshSourceGeometryData3D.new()
	var n := 0
	for m: MeshInstance3D in karte.find_children("*", "MeshInstance3D", true, false):
		if OHNE.any(func(s: String) -> bool: return String(m.name).begins_with(s)):
			continue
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
	print("GEBACKEN polys ", nm.get_polygon_count())
	var v: PackedVector3Array = nm.get_vertices()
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
					if b not in nb[a]: nb[a].append(b)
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
	var behalten := []
	var punkte := [START] + HERZEN
	var groesste := 0
	for gi in gruppen.size():
		groesste = maxi(groesste, gruppen[gi].size())
	for gi in gruppen.size():
		var g: Array = gruppen[gi]
		if g.size() <= 5: continue
		var dmin := 1e9
		for i in g:
			for x in nm.get_polygon(i):
				for p in punkte:
					dmin = minf(dmin, v[x].distance_to(p))
		print("GRUPPE ", gi, " polys ", g.size(), " abstand punkt ", snappedf(dmin, 0.1))
		if dmin < 2.5 or g.size() == groesste:
			behalten.append_array(g)
	for p in punkte:
		var best := Vector3.INF
		var bd := 1e9
		for i in behalten:
			for x in nm.get_polygon(i):
				var dd: float = v[x].distance_to(p)
				if dd < bd: bd = dd; best = v[x]
		print("PUNKT ", p, " naechster Netzpunkt ", best, " abstand ", snappedf(bd, 0.1))
	var neu := NavigationMesh.new()
	for e in ["cell_size", "cell_height", "agent_radius", "agent_height", "agent_max_climb", "agent_max_slope", "edge_max_length"]:
		neu.set(e, nm.get(e))
	neu.set_vertices(v)
	for i in behalten:
		neu.add_polygon(nm.get_polygon(i))
	var err := ResourceSaver.save(neu, "res://modelle/laufnetz2.res")
	print("LAUFNETZ2 error ", err, " polys behalten ", behalten.size())
	quit()