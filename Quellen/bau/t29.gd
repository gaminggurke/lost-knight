extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t19.gd"
func run():
	await warte(3.5); m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; await warte(0.5); m.hud.visible = false
	for n in m.get_children(): if n is CanvasLayer and n != m.hud: n.visible = false
	var c := Camera3D.new(); c.fov = 46; c.far = 1500; root.add_child(c); g.schutz = 999.0; g.ult_ladung = 10; g.ulti(); await warte(2.2)
	var p = g.modell.global_position
	for a in [[Vector3(0.7, 1.3, 2.4), "vorn"], [Vector3(2.4, 1.3, 0.2), "seite"], [Vector3(-0.6, 1.3, -2.4), "hinten"]]:
		c.global_position = p + a[0]; c.look_at(p + Vector3(0, 1.1, 0)); c.make_current(); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "n_" + a[1] + ".png")
	quit()
