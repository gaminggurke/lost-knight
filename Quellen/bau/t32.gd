extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t19.gd"
func run():
	await warte(3.5); m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; await warte(0.5); m.hud.visible = false
	for n in m.get_children(): if n is CanvasLayer and n != m.hud: n.visible = false
	var c := Camera3D.new(); c.fov = 60; c.far = 1500; root.add_child(c)
	var i := 0
	for a in [[Vector3(0, 9, 14), Vector3(0, 0, -6)], [Vector3(12, 6, -20), Vector3(6, 1, 0)], [Vector3(-14, 5, 20), Vector3(5, 1, 8)], [Vector3(3, 2.2, 6), Vector3(0, 0.5, -4)], [Vector3(16, 5, -4), Vector3(10, -1, 8)], [Vector3(14, 18.5, 13), Vector3(18, 16.5, 18)]]:
		c.global_position = a[0]; c.look_at(a[1]); c.make_current(); await warte(0.3); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "k_%d.png" % i); i += 1
	quit()
