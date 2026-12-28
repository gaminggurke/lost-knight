extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(4.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false; await warte(0.5)
	for n in m.get_children(): if n is CanvasLayer: n.visible = false
	var c := Camera3D.new(); c.fov = 42; c.far = 1500; root.add_child(c)
	var bilder := []
	for h in 3:
		g.neu_anfangen(); g._versetzen(Vector3(12, 16.8, 17.2)); m.wellen.neu(); m.wellen.laeuft = false; g.kamera_yaw = 0.0; await warte(0.2)
		var x = gegner("boden", Vector3(12.1, 16.74, 13.4)); x.leben = 3 if h < 2 else 2; await warte(1.75)
		c.make_current(); c.global_position = g.global_position + Vector3(4.6, 1.5, 0.8); c.look_at(g.global_position + Vector3(0, 0.95, -0.9))
		g.naechster_angriff = h + 1; g.letzter_hieb = Time.get_ticks_msec(); g.angreifen(); var hb = g.hieb
		for z in [hb.von - 0.07, hb.von + 0.02, hb.von + 0.06, hb.von + 0.10, hb.bis + 0.06]:
			while g.angriff_zeit < z and g.angriff_zeit > 0.0: await process_frame
			await RenderingServer.frame_post_draw; bilder.append(root.get_texture().get_image())
		await warte(0.6)
	for i in bilder.size(): bilder[i].save_png(W + "h_%02d.png" % i)
	quit()