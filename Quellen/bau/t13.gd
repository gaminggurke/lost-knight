extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(4.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false; await warte(0.5)
	var c := Camera3D.new(); c.fov = 45; c.far = 1500; root.add_child(c)
	var bilder := []
	for h in 3:
		g.neu_anfangen(); g._versetzen(Vector3(0, 0.1, -7)); m.wellen.neu(); m.wellen.laeuft = false; g.kamera_yaw = 0.0; await warte(0.2)
		var x = gegner("boden", Vector3(0.1, 0, -10.6)); x.leben = 3 if h < 2 else 2; var y = gegner("boden", Vector3(1.2, 0, -10.9)); y.leben = 9; await warte(1.75)
		c.make_current(); c.global_position = g.global_position + Vector3(4.2, 1.5, -1.2); c.look_at(g.global_position + Vector3(0, 1.0, -1.2))
		g.naechster_angriff = h + 1; g.letzter_hieb = Time.get_ticks_msec(); g.angreifen(); var hb = g.hieb
		for z in [hb.von - 0.07, hb.von + 0.02, hb.von + 0.05, hb.von + 0.09, hb.bis + 0.04]:
			while g.angriff_zeit < z and g.angriff_zeit > 0.0: await process_frame
			await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
		await warte(0.6)
	for i in bilder.size(): bilder[i].save_png(W + "h_%02d.png" % i)
	# Obere Etage
	g.kamera.make_current(); g.neu_anfangen(); g._versetzen(Vector3(14, 6, 6)); m.wellen.neu(); m.wellen.laeuft = false; g.kamera_yaw = PI
	var e = gegner("engel", Vector3(14, 1.5, 9)); var b = gegner("boden", Vector3(12, 1.7, 15)); e.nr = 3; e.pause = 1.0
	taste(KEY_SPACE, true); await warte(3.6); taste(KEY_W, true); await foto("u_0"); await warte(2.6); taste(KEY_SPACE, false); taste(KEY_W, false); await warte(1.2)
	printerr("OBEN ", g.global_position, " boden ", g.boden, " rest ", g.flug_rest); await foto("u_1")
	m.wellen.am_leben.append(b); m.wellen.am_leben.append(e); m.wellen.nr = 3; m.wellen.offen = ["boden", "boden", "engel"]; m.wellen.laeuft = true
	for i in 10:
		await warte(1.0); g.leben = 5
		if i in [2, 4, 6, 8]: await foto("u_%d" % (i / 2 + 1))
		printerr("  ", i, " ", m.wellen.am_leben.map(func(q): return [q.art, q.zustand, q.global_position.snapped(Vector3.ONE * .1)]), " ok ", m.wellen.ebene_ok)
	printerr("FPS ", Engine.get_frames_per_second()); quit()