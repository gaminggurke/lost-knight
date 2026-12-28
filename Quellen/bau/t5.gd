extends SceneTree
# Bot spielt mehrere Wellen im Zeitraffer; am Ende Tod und Neustart
var m; var g
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func warte(s): await create_timer(s).timeout
func run():
	Engine.time_scale = 3.0; Engine.max_physics_steps_per_frame = 60
	await warte(1.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin")
	m.menue._los()
	g.verletzt.connect(func(): treffer += 1)
	m.wellen.welle_beginnt.connect(func(n): printerr("WELLE ", n, " bei ", int(t), "s  treffer bisher ", treffer, " plan ", m.wellen.offen))
	var alt := 0.0
	while t < 170.0:
		await warte(0.05); t += 0.05
		if g.leben < 5: g.leben = 5
		var nah = null; var d := 99.0
		for e in m.wellen.am_leben:
			if is_instance_valid(e):
				var x = e.global_position.distance_to(g.global_position)
				if x < d: d = x; nah = e
		if nah:
			var z = nah.global_position - g.global_position; g.kamera_yaw = atan2(-z.x, -z.z)
			if d < 2.0 and g.angriff_zeit == 0.0 and randf() < 0.12: g.angreifen()
			if d < 7.0 and g.spezial_pause <= 0.0 and m.wellen.am_leben.size() >= 3: g.besondere_attacke(); spez += 1
		if t - alt > 40.0:
			alt = t
			for e in m.wellen.am_leben: printerr("  ", int(t), "s ", e.art, " z", e.zustand, " d=", snappedf(e.global_position.distance_to(g.global_position), .1), " ", e.global_position.snapped(Vector3.ONE * .1))
	printerr("ENDE welle ", m.wellen.nr, " angreifer ", preload("res://gegner.gd").angreifer, " treffer ", treffer, " E ", spez)
	g.leben = 1; g.schutz = 0.0; g.block_pause = 9.0; g.treffer(g.global_position + Vector3.FORWARD)
	await warte(2.5); printerr("TOT ", g.zustand, " leben ", g.leben, " laeuft ", m.wellen.laeuft)
	printerr('MENUE ', m.menue.zustand, ' hud ', m.hud.visible); m.menue._los()
	await warte(6.5); printerr("NEU ", g.zustand, " leben ", g.leben, " welle ", m.wellen.nr)
	quit()
var spez := 0
var treffer := 0
var t := 0.0