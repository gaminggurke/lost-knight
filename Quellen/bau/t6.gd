extends SceneTree
var m; var g; var bilder := true
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func bild(n):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("/var/home/cornichon/Downloads/minigame/Quellen/bau/work/m_%s.png" % n)
func taste(k, an):
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = an; Input.parse_input_event(e)
func warte(s): await create_timer(s).timeout
func run():
	await warte(2.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); var me = m.menue
	printerr("START zustand ", me.zustand, " maus ", Input.mouse_mode, " wellen ", m.wellen.laeuft); await bild("start")
	me._hilfe_zeigen(); await warte(0.4); await bild("hilfe"); taste(KEY_ESCAPE, true); taste(KEY_ESCAPE, false); await warte(0.3); printerr("ESC in Hilfe -> ", me.zustand, " sichtbar ", me.visible)
	me._los(); await warte(0.5); printerr("SPIEL maus ", Input.mouse_mode, " kamera ", g.kamera.current); m.wellen.laeuft = false
	taste(KEY_ESCAPE, true); taste(KEY_ESCAPE, false); await warte(0.4); await bild("pause"); printerr("PAUSE ", paused); taste(KEY_ESCAPE, true); taste(KEY_ESCAPE, false); await warte(0.2); printerr("WEITER ", not paused, " ", me.visible)
	# Flugzeit mit Zwischenlandung
	g.kamera_yaw = 0.0; g.zoom = 2.3; taste(KEY_SPACE, true); await warte(4.0); await bild("flug"); var r1 = g.flug_rest; taste(KEY_SPACE, false); taste(KEY_CTRL, true); await warte(1.6); taste(KEY_CTRL, false)
	var r2 = g.flug_rest; await warte(1.0); printerr("REST nach Flug ", snappedf(r1, .1), " gelandet ", g.boden, " ", snappedf(r2, .1), " nach 1s Boden ", snappedf(g.flug_rest, .1))
	taste(KEY_SPACE, true); var t := 0.0
	while g.flug_ruhe <= 0.0 and t < 12.0: await warte(0.05); t += 0.05
	printerr("LEER nach ", snappedf(t, .1), "s hoehe ", snappedf(g.global_position.y, .1), " fliegt ", g.fliegt)
	for i in 5: await warte(0.2); await bild("ein%d" % i)
	await warte(1.0); printerr("RUHE ", snappedf(g.flug_ruhe, .1), " boden ", g.boden, " fliegt ", g.fliegt); await bild("zu"); taste(KEY_SPACE, false); await warte(0.3); taste(KEY_SPACE, true); await warte(0.6); printerr("SPRUNG in Ruhe fliegt ", g.fliegt, " y ", snappedf(g.global_position.y, .1)); taste(KEY_SPACE, false)
	while g.flug_ruhe > 1.0: await warte(0.02)
	for i in 5: await warte(0.18); await bild("aus%d" % i)
	await warte(0.4); printerr("WIEDER VOLL ", g.flug_rest, " klappe ", g.klappe)
	# Abgrund
	m.wellen.nr = 3; g.start(Vector3(6.0, 2.0, -20.0)); g.velocity = Vector3.ZERO; await warte(1.1); await bild("sturz"); await warte(3.0)
	printerr("ABGRUND leben ", g.leben, " y ", g.global_position.y, " menue ", me.zustand); await bild("ende")
	me._los(); await warte(1.0); printerr("NOCHMAL leben ", g.leben, " ", g.zustand, " y ", g.global_position.y, " wellen ", m.wellen.laeuft, " nr ", m.wellen.nr); await bild("neu")
	quit()