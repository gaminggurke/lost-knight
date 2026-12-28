extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
var bilder := []
var c: Camera3D
func hieb(name, l, sprung, foto_an, seite):
	var y: float = g.global_position.y; var t0 := Time.get_ticks_msec(); var naechstes := t0; var minz := 99.0
	g.angreifen(); printerr(name, " start y ", snappedf(y, .01), " laeuft ", g.hieb_sturz > 0.0, " angriff ", g.angriff_zeit)
	var weit := 0; var tl := 0
	while g.hieb_sturz > 0.0 and Time.get_ticks_msec() - t0 < 3000:
		if foto_an and Time.get_ticks_msec() >= naechstes and bilder.size() < 12:
			naechstes = Time.get_ticks_msec() + 30
			if seite: var p = g.global_position; c.global_position = p + Vector3(2.2, 1.1, -1.9); c.look_at(p + Vector3.UP * 0.8)
			await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
		await process_frame
	printerr("  dauer ", (Time.get_ticks_msec() - t0) / 1000.0, " y ", snappedf(g.global_position.y, .01), " boden ", g.boden, " tot ", l.map(func(x): return not is_instance_valid(x) or not x.lebt()), " leben ", g.leben)
	if foto_an: await warte(0.25); await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
func neu(ort):
	g.neu_anfangen(); g._versetzen(ort); g.kamera_yaw = 0.0; g.kamera_pitch = -0.35; m.wellen.neu(); m.wellen.laeuft = false; await warte(0.7); g.schutz = 99.0
func run():
	await warte(3.5); m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false
	c = Camera3D.new(); c.fov = 55; c.far = 1500; root.add_child(c)
	# 1. Sprung, Seitenansicht
	await neu(Vector3(0, 0.1, 0)); c.make_current()
	taste(KEY_SPACE, true); await warte(0.05); taste(KEY_SPACE, false); await warte(0.35)
	await hieb("SPRUNG", [], true, true, true); for i in bilder.size(): bilder[i].save_png(W + "s_%02d.png" % i)
	var n1 := bilder.size(); bilder = []
	# 2. Aus dem Flug: einer genau darunter, einer in der Luft darunter, einer 2 m daneben
	await neu(Vector3(0, 0.1, 0)); g.kamera.make_current()
	taste(KEY_SPACE, true); await warte(2.4); taste(KEY_SPACE, false)
	var p = g.global_position
	var l := [gegner("boden", Vector3(p.x, 0, p.z - 0.4)), gegner("engel", Vector3(p.x + 0.3, p.y * 0.45, p.z - 0.3)), gegner("boden", Vector3(p.x + 2.4, 0, p.z - 0.2))]
	for x in l: x.zustand = 1; x.zeit = 1.0; x.set_physics_process(false)
	await hieb("FLUG", l, false, true, false); for i in bilder.size(): bilder[i].save_png(W + "f_%02d.png" % i)
	# 3. Boden: normaler Hieb
	await neu(Vector3(0, 0.1, 0)); await hieb("BODEN", [], false, false, false)
	await warte(1.0); g.neu_anfangen(); await warte(0.6)
	taste(KEY_SPACE, true); await warte(1.0); g.angreifen(); await warte(1.2); printerr("LEERTASTE GEHALTEN boden ", g.boden, " fliegt ", g.fliegt, " y ", snappedf(g.global_position.y, .1)); taste(KEY_SPACE, false)
	taste(KEY_SPACE, true); await warte(1.0); g.angreifen(); await warte(0.05); g.neu_anfangen(); await warte(0.5); printerr("NEUSTART ", g.hieb_sturz, " ", g.boden, " ts ", Engine.time_scale)
	quit()
