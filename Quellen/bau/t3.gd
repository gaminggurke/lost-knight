extends SceneTree
var m; var g
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func bild(n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("/var/home/cornichon/Downloads/minigame/Quellen/bau/work/k_%s.png" % n)
func maus(b, an):
	var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = an; Input.parse_input_event(e)
func warte(s): await create_timer(s).timeout
func run():
	await warte(1.0)
	DisplayServer.window_set_size(Vector2i(960, 640))
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.wellen.laeuft = false; m.wellen.nr = 3
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	await warte(0.5)
	for art in ["boden", "engel"]:
		var ok = false
		while not ok: ok = m.wellen.erscheinen(art)
		var e = m.wellen.am_leben[-1]; e.pause = 6.0
		var l = m.wellen.loecher[-1]
		# Kamera frei vor das Loch
		var c := Camera3D.new(); root.add_child(c); var n = l.global_basis.z
		c.global_position = l.global_position + n * 3.4 + n.cross(Vector3.UP) * 1.6 + Vector3.UP * 0.5; c.look_at(l.global_position, Vector3.UP); c.make_current()
		await warte(0.5); await bild(art + "1"); await warte(0.65); await bild(art + "2"); await warte(0.8); await bild(art + "3"); await warte(1.2)
		g.kamera.make_current(); c.queue_free()
	for e in m.wellen.am_leben: e.pause = 0.0
	# Kampf: Bot schlaegt zu, wenn jemand nahe ist
	var n := 0; var t := 0.0; var fps := []
	while t < 24.0:
		await warte(0.05); t += 0.05; fps.append(Engine.get_frames_per_second())
		var nah = null; var d := 99.0
		for e in m.wellen.am_leben:
			var x = e.global_position.distance_to(g.global_position)
			if x < d: d = x; nah = e
		if nah:
			var z = nah.global_position - g.global_position; g.kamera_yaw = lerp_angle(g.kamera_yaw, atan2(-z.x, -z.z), 0.15)
			if d < 2.0 and t > 5.0 and g.angriff_zeit == 0.0 and randf() < 0.10: g.angreifen()
		elif t < 18.0:
			m.wellen.erscheinen(["boden", "engel"].pick_random())
		if n < 14 and t > 2.0 + n * 1.1: await bild("f%02d" % n); n += 1
	printerr("LEBEN ", g.leben, " uebrig ", m.wellen.am_leben.size(), " angreifer ", preload("res://gegner.gd").angreifer, " fps min ", fps.slice(40).min(), " mittel ", fps.slice(40).reduce(func(a, b): return a + b) / (fps.size() - 40))
	quit()