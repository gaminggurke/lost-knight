extends SceneTree
# Bilder: Treppe, Sprung, Flug, Block, Loch, Kampf
var m; var g; var nr := 0
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func bild(n):
	printerr('BILD ', n, ' ', Time.get_ticks_msec())
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("/var/home/cornichon/Downloads/minigame/Quellen/bau/work/t_%s.png" % n)
func taste(k, an):
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = an; Input.parse_input_event(e)
func maus(b, an):
	var e := InputEventMouseButton.new(); e.button_index = b; e.pressed = an; Input.parse_input_event(e)
func warte(s): await create_timer(s).timeout
func run():
	await warte(1.0)
	DisplayServer.window_set_size(Vector2i(960, 640))
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.wellen.laeuft = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	await warte(0.6)
	# Treppe hoch: Verlauf messen
	g.start(Vector3(-2, 0.1, 2.0)); g.kamera_yaw = PI; g.zoom = 2.6; g.kamera_pitch = -0.1
	await warte(0.6)
	taste(KEY_W, true)
	var ys := []; var vmin := 9.0
	for i in 34:
		await warte(0.1); ys.append(snappedf(g.global_position.y, .01))
		if i > 4: vmin = minf(vmin, Vector2(g.velocity.x, g.velocity.z).length())
		if i == 14: g.kamera_yaw = PI
		if i == 16: await bild("treppe1")
		if i == 21: await bild("treppe2")
	taste(KEY_W, false)
	printerr("TREPPE ", ys, " langsamstes=", snappedf(vmin, .01), " z=", g.global_position.z)
	g.start(Vector3(-2, 1.0, 5.0)); g.kamera_yaw = PI * 0.5; g.modell.rotation.y = PI; await warte(1.0); print("STEHT ", g.global_position, " hub ", g.fuesse.hub, " becken ", g.fuesse.becken); await bild("stufe_steht")
	g.start(Vector3(1.0, 0.1, 1.5)); g.kamera_yaw = 0.4; await warte(0.5)
	taste(KEY_SPACE, true); await warte(0.25); await bild("sprung"); await warte(0.7); await bild("flug1"); await warte(0.35); await bild("flug2")
	g.kamera_yaw = PI + 0.4; await warte(0.3); await bild("flug_hinten"); taste(KEY_SPACE, false); taste(KEY_W, true); await warte(0.6); print("GLEITEN ", g.zustand, g.velocity); await bild("gleiten"); taste(KEY_W, false)
	taste(KEY_CTRL, true); await warte(1.4); taste(KEY_CTRL, false); print("LANDUNG boden=", g.boden, " ", g.zustand)
	g.start(Vector3(1.0, 0.1, 0)); g.kamera_yaw = 0.0; await warte(0.4); g.modell.rotation.y = PI
	maus(MOUSE_BUTTON_RIGHT, true); await warte(0.5); g.kamera_yaw = 0.0; await bild("block_hinten")
	printerr("BLOCK ", g.blockt, " ", g.treffer(g.global_position + Vector3(0, 0, -1)), " pause ", g.block_pause, " leben ", g.leben); await warte(0.08); await bild("block_treffer")
	await warte(0.5); print("GLEICH NOCHMAL ", g.treffer(g.global_position + Vector3(0, 0, -1)), " leben ", g.leben); await warte(0.12); await bild("getroffen"); maus(MOUSE_BUTTON_RIGHT, false)
	quit()