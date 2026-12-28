extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
var anzahl := 0
func lauf(pre, ort, zeiten, cam, art):
	g.neu_anfangen(); g._versetzen(ort); g.kamera_yaw = 0.0; g.kamera_pitch = -0.22; m.wellen.neu(); m.wellen.laeuft = false; await warte(0.6)
	var l := []
	for i in anzahl:
		var o = Vector3(cos(i * 0.63 + 0.3), 0, sin(i * 0.63 + 0.3)) * (3.0 + i % 4 * 1.6)
		var p = NavigationServer3D.map_get_closest_point(m.wellen.netz, ort + o)
		l.append(gegner("engel" if i % 3 == 0 else "boden", p + Vector3.UP * (2.2 if i % 3 == 0 else 0.0)))
	await warte(1.9)
	if cam: cam.make_current()
	else: g.kamera.make_current()
	g.ult_ladung = 10; taste(KEY_Q, true); taste(KEY_Q, false); await physics_frame; await physics_frame
	var bilder := []; var dt := 0.0; var n := 0
	for z in zeiten:
		while g.ult_zeit < z and g.ult_zeit > 0.0:
			await process_frame
			dt = maxf(dt, root.get_process_delta_time()); n += 1
			if cam:
				var p = g.modell.global_position; cam.global_position = p + art; cam.look_at(p + Vector3(0, 1.1, 0))
		await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
	while g.ult_zeit > 0.0: await process_frame
	await warte(0.4); await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
	for i in bilder.size(): bilder[i].save_png(W + "%s_%02d.png" % [pre, i])
	printerr(pre, " tot ", l.filter(func(x): return not is_instance_valid(x) or not x.lebt()).size(), "/", l.size(), " leben ", g.leben, " ladung ", g.ult_ladung, " maxdt ", snappedf(dt, .001), " bilder ", n, " ts ", Engine.time_scale, " pos ", g.global_position, " sichtbar ", g.ult_effekt.ruestung.visible, g.ult_effekt.koerper.visible, g.ult_effekt.schild.visible)
func run():
	await warte(4.0)
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "menue.png"); printerr("TITEL ", ProjectSettings.get_setting("application/config/name")); m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; await warte(0.5); m.hud.ausblenden()
	for n in m.get_children(): if n is CanvasLayer and n != m.hud: n.visible = false
	var c := Camera3D.new(); c.fov = 46; c.far = 1500; root.add_child(c); m.hud.visible = false
	anzahl = 0
	await lauf("c", Vector3(0, 0.1, -7), [0.95, 1.15, 1.6, 2.6, 4.35, 4.8], c, Vector3(0.8, 0.9, 3.4))
	anzahl = 8
	await lauf("a", Vector3(0, 0.1, 0), [0.95, 1.15, 1.6, 2.6, 4.35, 4.8], null, null)
	quit()
