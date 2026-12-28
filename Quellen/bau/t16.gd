extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(4.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false; await warte(0.5)
	for n in m.get_children(): if n is CanvasLayer: n.visible = false
	var c := Camera3D.new(); c.fov = 20; root.add_child(c); g.neu_anfangen(); g._versetzen(Vector3(12, 16.8, 17)); g.kamera_yaw = 0.0; await warte(1.2); c.make_current()
	for i in 10:
		if i == 5: taste(KEY_W, true); await warte(0.4)
		var a = g.modell.rotation.y + [0.0, 0.5, -0.5, PI + 0.3, PI - 0.3][i % 5]
		var v := Vector3(sin(a), 0, cos(a)); await process_frame; c.global_position = g.global_position + v * 1.7 + Vector3(0, 0.75, 0); c.look_at(g.global_position + Vector3(0, 0.82, 0)); await foto("k_%d" % i)
	taste(KEY_W, false); quit()
