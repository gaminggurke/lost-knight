extends SceneTree
var m; var g
const W := "/var/home/cornichon/Downloads/minigame/Quellen/bau/work/"
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func warte(s): await create_timer(s).timeout
func taste(k, an):
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = an; Input.parse_input_event(e)
func gegner(art, p):
	var x = load("res://gegner.gd").new(); x.art = art; x.spielerin = g; x.netz = m.wellen.netz; x.nr = 1; x.leben = 3; x.pause = 9.0; x.feder_pause = 9.0
	m.wellen.add_child(x); x.erscheinen(p, Vector3(0, 0, 1)); return x
func serie(pre, zeiten, cam):
	var l := []; var bilder := {}
	taste(KEY_E, true); taste(KEY_E, false)
	await physics_frame; await physics_frame
	for z in zeiten:
		while g.spezial_zeit < z and g.spezial_zeit > 0.0: await process_frame
		if cam:
			var p = g.get_global_transform_interpolated().origin
			cam.global_position = p + Vector3(2.2, 2.3, 2.6); cam.look_at(p + Vector3(0, 1.0, -0.6))
		await RenderingServer.frame_post_draw
		l.append(snappedf(g.spezial_zeit, .01)); bilder[z] = root.get_texture().get_image()
	for z in bilder: bilder[z].save_png(W + "%s_%s.png" % [pre, zeiten.find(z)])
	printerr(pre, " zeiten ", l, " pos ", g.global_position, " fps ", Engine.get_frames_per_second())
func run():
	await warte(2.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false
	await warte(0.5)
	for durch in 2:
		g.neu_anfangen(); g.kamera_yaw = 0.0; g.spezial_pause = 0.0; m.wellen.neu(); m.wellen.laeuft = false
		await warte(0.4)
		var l := [gegner("boden", Vector3(0.2, 0, -4.0)), gegner("boden", Vector3(-0.3, 0, -6.5)), gegner("boden", Vector3(1.9, 0, -8.5)), gegner("boden", Vector3(-1.8, 0, -9.5)), gegner("engel", Vector3(0.6, 0.6, -11))]
		await warte(1.6)
		for x in l: printerr("  ", x.art, " ", x.global_position, " z", x.zustand)
		var c = null
		if durch == 1: c = Camera3D.new(); c.fov = 60; root.add_child(c); c.make_current()
		await serie("s%d" % durch, [0.15, 0.3, 0.45, 0.62, 0.78, 0.9, 1.04, 1.2, 1.28, 1.36, 1.46, 1.6, 1.8, 1.98, 2.08], c)
		await warte(0.6)
		for x in l: printerr("  tot ", not is_instance_valid(x) or not x.lebt())
		printerr("ENDE t ", g.spezial_zeit, " pause ", g.spezial_pause, " leben ", g.leben, " ts ", Engine.time_scale)
	quit()