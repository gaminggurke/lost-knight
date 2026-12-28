extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(4.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); await warte(1.0)
	var n := 0; var t0 := Time.get_ticks_msec(); var probe := false
	while g.ult_ladung < 10 and Time.get_ticks_msec() - t0 < 90000:
		g.leben = 5; g.schutz = 1.0
		for x in get_nodes_in_group("gegner"):
			if x.lebt() and g.ult_ladung < 10: x.toeten(Vector3.FORWARD, 3.0); n += 1; if not x.lebt(): pass
		if g.ult_ladung == 5 or (g.ult_ladung > 2 and not probe): probe = true; taste(KEY_Q, true); taste(KEY_Q, false); await physics_frame; await physics_frame; printerr("Q bei ", g.ult_ladung, " -> laeuft ", g.ult_zeit > 0.0)
		await warte(0.2)
	printerr("ladung ", g.ult_ladung, " schlaege ", n)
	taste(KEY_Q, true); taste(KEY_Q, false); await physics_frame; await physics_frame; await physics_frame; printerr("Q voll -> laeuft ", g.ult_zeit > 0.0, " ladung ", g.ult_ladung)
	await warte(2.0); g.neu_anfangen(); await warte(0.3)
	printerr("Neustart mitten drin: ult ", g.ult_zeit, " ruestung ", g.ult_effekt.ruestung.visible, " kleidung ", g.ult_effekt.koerper.visible, " ts ", Engine.time_scale, " hoehe ", g.modell.position.y)
	quit()
