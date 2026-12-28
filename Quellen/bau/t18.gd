extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(4.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false; await warte(0.5)
	for n in m.get_children(): if n is CanvasLayer: n.visible = false
	var c := Camera3D.new(); c.fov = 40; c.far = 300; root.add_child(c); c.make_current()
	g.neu_anfangen(); g._versetzen(Vector3(12, 16.8, 17)); g.kamera_yaw = 0.0; await warte(0.8)
	var x = gegner("boden", g.global_position + g.modell.global_basis.z * 2.5); x.leben = 99; x.pause = 99.0
	await warte(0.4)
	var nr := 0
	for h in 3:
		x.global_position = g.global_position + g.modell.global_basis.z * 2.5
		g.naechster_angriff = h + 1; g.letzter_hieb = Time.get_ticks_msec(); g.angreifen()
		for w in [0.12, 0.2, 0.2, 0.2]:
			await warte(w)
			var hinten := -g.modell.global_basis.z
			c.global_position = g.global_position + hinten * 2.4 + g.modell.global_basis.x * 1.0 + Vector3(0, 1.25, 0)
			c.look_at(g.global_position + g.modell.global_basis.x * 0.2 + Vector3(0, 0.75, 0))
			await foto("h_%d" % nr); nr += 1
		await warte(1.0)
	var hinten := -g.modell.global_basis.z
	c.global_position = g.global_position + hinten * 2.4 + g.modell.global_basis.x * 1.0 + Vector3(0, 1.25, 0)
	c.look_at(g.global_position + Vector3(0, 0.75, 0))
	await foto("h_%d" % nr)
	# Sprung und Fall
	g.neu_anfangen(); g._versetzen(Vector3(14, 12, 4)); g.kamera_yaw = 0.0
	await warte(0.25)
	for i in 4:
		await warte(0.42)
		var hi := -g.modell.global_basis.z
		c.global_position = g.global_position + hi * 2.8 + Vector3(0, 1.15, 0)
		c.look_at(g.global_position + Vector3(0, 0.7, 0))
		await foto("f_%d" % i)
	await warte(0.5)
	var hi := -g.modell.global_basis.z
	c.global_position = g.global_position + hi * 2.8 + Vector3(0, 1.15, 0)
	c.look_at(g.global_position + Vector3(0, 0.7, 0))
	await foto("f_4")
	quit()
