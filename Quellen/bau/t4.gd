extends SceneTree
# Misst Fusskontakt auf Treppe und Haarbewegung beim Springen, macht Nahbilder von der Seite
var m; var g; var werte := {}; var spur := []; var letzte := {}; var haar := []; var modus := ""
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func bild(n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("/var/home/cornichon/Downloads/minigame/Quellen/bau/work/n_%s.png" % n)
func taste(k, an):
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = an; Input.parse_input_event(e)
func warte(s): await create_timer(s).timeout
func messen():
	if modus == "": return
	var s = g.skelett
	var t = s.global_transform
	if modus == "haar":
		for b in s.get_bone_count():
			var n = s.get_bone_name(b)
			if n.begins_with("haar"):
				var p = s.get_bone_global_pose(b).origin
				if letzte.has(b): haar.append(p.distance_to(letzte[b]) * 120.0)
				letzte[b] = p
		return
	var fehl := []
	for f in ["footR", "footL"]:
		var p = t * s.get_bone_global_pose(s.find_bone(f)).origin
		var h = g.strahl(p + Vector3.UP * .5, p + Vector3.DOWN * .8)
		if h: fehl.append(p.y - h.position.y - 0.18)
	if fehl.size() == 2:
		if not werte.has(modus): werte[modus] = []
		werte[modus].append(minf(absf(fehl[0]), absf(fehl[1])))
func run():
	await warte(1.0)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.wellen.laeuft = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	await warte(1.0)
	for h in m.herzen: printerr("HERZ ", h.global_position.snapped(Vector3.ONE * .1))
	g.skelett.skeleton_updated.connect(messen)
	var c := Camera3D.new(); root.add_child(c); c.fov = 40
	for lauf in [["geh_hoch", KEY_S, 1.8, false, 4.2], ["geh_runter", KEY_W, 7.4, false, 4.2], ["renn_hoch", KEY_S, 1.0, true, 1.5], ["renn_runter", KEY_W, 7.4, true, 1.5]]:
		g.start(Vector3(-2, 1.8 if lauf[2] > 5 else 0.1, lauf[2])); g.kamera_yaw = 0; await warte(0.8)
		if lauf[3]: taste(KEY_SHIFT, true)
		taste(lauf[1], true); await warte(0.25); modus = lauf[0]
		c.make_current()
		var n := int(lauf[4] / 0.05)
		for i in n:
			await warte(0.05); c.global_position = g.global_position + Vector3(2.6, 0.5, 0.0); c.look_at(g.global_position + Vector3.UP * 0.55)
			if i in ([n / 4, n / 3, n / 2, n * 2 / 3] if not lauf[3] else [n / 3, n / 2]): await bild(lauf[0] + str(i * 100 / n))
		modus = ""; taste(lauf[1], false); taste(KEY_SHIFT, false)
	for k in werte:
		var a = werte[k]; a.sort(); printerr("FUSS ", k, " mittlere Abweichung cm ", snappedf(a[a.size() / 2] * 100, .1), "  90% ", snappedf(a[a.size() * 9 / 10] * 100, .1), "  max ", snappedf(a[-1] * 100, .1))
	g.start(Vector3(-2, 0.1, 0)); g.kamera_yaw = 0; await warte(1.0); modus = "haar"
	taste(KEY_SPACE, true); await warte(0.12); taste(KEY_SPACE, false)
	for i in 6:
		c.global_position = g.global_position + Vector3(2.8, 1.1, 0.8); c.look_at(g.global_position + Vector3.UP * 1.0); await bild("sprung%d" % i); await warte(0.17)
	await warte(0.6); modus = ""; haar.sort(); printerr("HAAR m/s median ", snappedf(haar[haar.size() / 2], .01), " 99% ", snappedf(haar[haar.size() * 99 / 100], .01), " max ", snappedf(haar[-1], .01))
	quit()