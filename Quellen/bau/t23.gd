extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(3.5); m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; await warte(1.0); g.schutz = 999.0
	var ton = m.get_children().filter(func(x): return "zuletzt" in x)[0]
	var e = gegner("engel", Vector3(0, 1.5, -5)); var n := 0; var alt := 0; var t0 := Time.get_ticks_msec(); await warte(2.0); t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 5000:
		await physics_frame
		if ton.zuletzt.get("fluegel", 0) != alt: alt = ton.zuletzt.get("fluegel", 0); n += 1
	printerr("ENGEL schlaege in 5 s ", n, " anim ", e.ap.current_animation)
	g.ult_ladung = 9; g.kill(); printerr("bereit ", ton.zuletzt.has("q_bereit")); g.schutz = 0.0; g.treffer(Vector3.ZERO); printerr("schmerz ", ton.zuletzt.has("frau_schmerz")); g.besondere_attacke(); printerr("e ", ton.zuletzt.has("e_laden")); g.neu_anfangen(); g.ult_ladung = 10; g.ulti(); printerr("q ", ton.zuletzt.has("q_laden")); m._los(); g.schutz = 0.0; g.leben = 1; g.treffer(Vector3.ZERO); printerr("tod ", ton.zuletzt.has("frau_tod"))
	ton.stellen("Musik", 0.0); printerr("stumm ", AudioServer.is_bus_mute(AudioServer.get_bus_index("Musik")))
	quit()
