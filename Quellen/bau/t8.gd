extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t7.gd"
func run():
	await warte(2.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false
	await warte(0.5)
	# Fallen
	taste(KEY_SPACE, true); await warte(2.2); var h = g.global_position.y; taste(KEY_SPACE, false)
	var t0 := Time.get_ticks_msec(); await physics_frame; await physics_frame
	while not g.boden and Time.get_ticks_msec() - t0 < 6000: await physics_frame
	printerr("FALL aus ", snappedf(h, .1), " in ", (Time.get_ticks_msec() - t0) / 1000.0, "s leben ", g.leben)
	# Nochmal antippen: weiterfliegen moeglich
	taste(KEY_SPACE, true); await warte(1.5); taste(KEY_SPACE, false); await warte(0.15); taste(KEY_SPACE, true); await warte(0.4); printerr("WIEDER fliegt ", g.fliegt, " v ", g.velocity.y)
	# E in der Luft auf einen Engel
	var x = gegner("engel", g.global_position * Vector3(1, 0, 1) + Vector3(0, 2.5, -6)); x.pause = 9; await warte(1.5)
	taste(KEY_SPACE, false); var y0 = g.global_position.y; taste(KEY_E, true); taste(KEY_E, false); await warte(0.9); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "l_0.png")
	await warte(2.5); printerr("LUFT-E von y ", y0, " engel tot ", not is_instance_valid(x) or not x.lebt(), " jetzt y ", g.global_position.y, " boden ", g.boden)
	# Abgrund: rundum stossen
	var fallen := 0; var weiten := []
	for i in 12:
		g.neu_anfangen(); g.kamera_yaw = TAU * i / 12.0; await warte(0.3); g.spezial_pause = 0.0; var a = g.global_position
		taste(KEY_E, true); taste(KEY_E, false); await warte(3.0)
		weiten.append(snappedf(a.distance_to(g.global_position), .1)); if not g.lebt() or g.global_position.y < -2: fallen += 1
	printerr("ABGRUND gefallen ", fallen, " von 12, weiten ", weiten, " menue ", m.menue.zustand)
	# Federn
	m.menue._los(); m.wellen.laeuft = false; g.kamera_yaw = 0.0; g.neu_anfangen(); await warte(0.3)
	x = gegner("engel", Vector3(0.3, 1.0, -7)); x.nr = 7; x.pause = 30.0; x.feder_pause = 0.0
	var n := 0; var k := 0
	for i in 600:
		await process_frame
		var f = get_nodes_in_group("federn").size()
		if f > n: printerr("FEDERN ", f, " nach ", i)
		n = f
		if f > 0 and k < 5 and i % 9 == 0:
			await RenderingServer.frame_post_draw; k += 1; root.get_texture().get_image().save_png(W + "l_%d.png" % k)
	printerr("LEBEN nach Federn ", g.leben); quit()