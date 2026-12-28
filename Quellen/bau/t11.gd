extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t7.gd"
func foto(n, von = null, nach = null):
	if von != null:
		var c = root.get_node_or_null("Test"); 
		if c == null: c = Camera3D.new(); c.name = "Test"; c.fov = 60; c.far = 1500; root.add_child(c)
		c.make_current(); c.global_position = von; c.look_at(nach); 
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "%s.png" % n)
func run():
	await warte(3.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false
	printerr("LUFT ", m.wellen.luft_fertig, " ", m.wellen.luft.get_point_count())
	await foto("o_0", Vector3(14, 21.5, 11.5), Vector3(14, 16.5, 19)); await foto("o_1", Vector3(6, 20, 13), Vector3(24, 16.8, 18)); await foto("o_2", Vector3(14, 18.4, 18.5), Vector3(14, 16.6, 0))
	# Kombo gegen drei Zombies
	g.kamera.make_current(); g.neu_anfangen(); g.kamera_yaw = 0.0; await warte(0.5)
	var l := [gegner("boden", Vector3(0.1, 0, -3.2)), gegner("boden", Vector3(1.3, 0, -3.4)), gegner("boden", Vector3(-1.2, 0, -3.6))]
	for x in l: x.leben = 9
	await warte(1.8)
	var bilder := []
	for h in 3:
		g.angreifen(); printerr("HIEB ", g.hieb_nr); var hb = g.hieb; 
		for z in [hb.von - 0.05, hb.von + 0.05, hb.von + 0.09, hb.bis + 0.04]:
			while g.angriff_zeit < z and g.angriff_zeit > 0.0: await process_frame
			await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
		if h < 2: while g.angriff_zeit < 0.44 and g.angriff_zeit > 0.0: await process_frame
		if h < 2: g.vorgemerkt = false; g.angriff_zeit = 0.0; g.letzter_hieb = Time.get_ticks_msec()
	for i in bilder.size(): bilder[i].save_png(W + "h_%d.png" % i)
	printerr("LEBEN DER ZOMBIES ", l.map(func(x): return x.leben), " ts ", Engine.time_scale)
	# Sturz
	g.neu_anfangen(); m.wellen.neu(); m.wellen.laeuft = false; await warte(0.4)
	l = [gegner("boden", Vector3(1.5, 0, -2.0)), gegner("boden", Vector3(-1.8, 0, -1.4)), gegner("engel", Vector3(0.3, 5.0, -1.2))]
	taste(KEY_SPACE, true); await warte(1.9); taste(KEY_SPACE, false)
	printerr("HOEHE ", g.global_position.y); var t0 := Time.get_ticks_msec(); bilder = []
	taste(KEY_E, true); taste(KEY_E, false); await physics_frame; await physics_frame; await physics_frame; var phase := 0; var naechstes := t0 + 120
	while g.spezial_zeit > 0.0 and bilder.size() < 16:
		await process_frame
		if Time.get_ticks_msec() > naechstes:
			naechstes = Time.get_ticks_msec() + 95; await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image()); printerr("  z ", snappedf(g.spezial_zeit, .01), " y ", snappedf(g.global_position.y, .1), " sturz ", g.sturz)
	for i in bilder.size(): bilder[i].save_png(W + "e_%02d.png" % i)
	await warte(0.8); printerr("TOT ", l.map(func(x): return not is_instance_valid(x) or not x.lebt()), " leben ", g.leben, " ts ", Engine.time_scale, " boden ", g.boden)
	quit()