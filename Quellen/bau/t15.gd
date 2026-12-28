extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t7.gd"
func run():
	await warte(4.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; g.steuerbar = true; await warte(0.5)
	var rng := RandomNumberGenerator.new(); rng.seed = 5; var schlecht := 0; var art := {"sturz": 0, "gerade": 0}
	for i in 45:
		var p := Vector3(rng.randf_range(-3, 32), rng.randf_range(4, 22), rng.randf_range(-38, 18))
		var q := PhysicsShapeQueryParameters3D.new(); var k := SphereShape3D.new(); k.radius = 0.9; q.shape = k; q.transform.origin = p + Vector3.UP; q.collision_mask = 1
		if not m.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty(): continue
		g.neu_anfangen(); g._versetzen(p); g.kamera_yaw = rng.randf() * TAU; g.spezial_pause = 0.0; await physics_frame
		g.besondere_attacke(); var s = g.sturz; art["sturz" if s else "gerade"] += 1; await warte(2.7)
		if not g.lebt() or g.global_position.y < -3.0: schlecht += 1; printerr("SCHLECHT ", p.snapped(Vector3.ONE * .1), " sturz ", s, " ", g.sturz_ziel, " jetzt ", g.global_position)
	printerr("STURZ ", art, " schlecht ", schlecht)
	schlecht = 0; var n := 0
	for p in [Vector3(4.2, .3, -20), Vector3(3.6, .3, 0), Vector3(23, .3, -14), Vector3(-1, .3, -34), Vector3(14, 16.9, 13)]:
		for i in 8:
			g.neu_anfangen(); g._versetzen(NavigationServer3D.map_get_closest_point(m.wellen.netz, p) + Vector3.UP * 0.05); g.modell.rotation.y = TAU * i / 8.0; g.kamera_yaw = g.modell.rotation.y + PI; await warte(0.25); var y0 = g.global_position.y
			for h in 5: g.angreifen(); await warte(0.55); if g.angriff_zeit > 0.0: g.angreifen()
			await warte(0.5); n += 1
			if not g.lebt() or g.global_position.y < y0 - 1.2: schlecht += 1; printerr("KANTE ", p, " ", i, " ", g.global_position)
	printerr("HIEBE ", n, " schlecht ", schlecht); quit()