extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t7.gd"
func run():
	await warte(2.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false
	await warte(0.5); g.steuerbar = true
	var schlecht := 0; var ges := 0
	for p in [Vector3(0, .1, 0), Vector3(1.5, .1, -2), Vector3(-2, .1, -8), Vector3(0, .1, -20), Vector3(14, .1, -36), Vector3(27, .1, -14), Vector3(20, 2.2, 14), Vector3(8, 2, 14)]:
		var q = NavigationServer3D.map_get_closest_point(m.wellen.netz, p) + Vector3.UP * 0.1
		for i in 16:
			g.neu_anfangen(); g._versetzen(q); g.kamera_yaw = TAU * i / 16.0; await warte(0.15); g.spezial_pause = 0.0
			taste(KEY_E, true); taste(KEY_E, false); var log := []
			while g.spezial_zeit == 0.0: await physics_frame
			while g.spezial_zeit > 0.0:
				await physics_frame
				if g.spezial_zeit > 0.7 and g.spezial_zeit < 1.9 and Engine.get_physics_frames() % 5 == 0: log.append([snappedf(g.spezial_zeit, .01), g.global_position.snapped(Vector3.ONE * .1), g.boden, g.gebremst])
			await warte(1.0); ges += 1
			if not g.lebt() or g.global_position.y < -3.0:
				schlecht += 1; printerr("SCHLECHT ", q, " ", i, " ", g.global_position)
	printerr("GESAMT ", schlecht, " / ", ges); quit()