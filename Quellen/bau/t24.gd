extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
var vp
func mess(name, sek := 2.0):
	await warte(0.4)
	var n := 0; var t0 := Time.get_ticks_usec(); var gpu := 0.0; var cpu := 0.0; var mx := 0.0; var phy := 0.0; var pro := 0.0; var alt := t0
	while Time.get_ticks_usec() - t0 < sek * 1e6:
		await process_frame
		var j := Time.get_ticks_usec(); mx = maxf(mx, (j - alt) / 1000.0); alt = j
		n += 1; gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp); cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp)
		phy += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS); pro += Performance.get_monitor(Performance.TIME_PROCESS)
	printerr("LEIST ", name, " fps ", int(n / sek), " gpu_ms ", snappedf(gpu / n, .01), " cpu_ms ", snappedf(cpu / n, .01), " prozess ", snappedf(pro / n * 1000, .1), " physik ", snappedf(phy / n * 1000, .1), " max ", snappedf(mx, .1), " dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " calls ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " vram_mb ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)
func alle_(k): return m.find_children("*", k, true, false)
func run():
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	await warte(4.0)
	vp = root.get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); m.wellen.laeuft = false
	printerr("LEIST GPU ", RenderingServer.get_video_adapter_name(), " fenster ", root.size, " ram_mb ", OS.get_static_memory_usage() / 1048576)
	await mess("allein")
	for i in 10:
		var o = Vector3(cos(i * 0.63), 0, sin(i * 0.63)) * (3.0 + i % 4 * 1.4)
		var p = NavigationServer3D.map_get_closest_point(m.wellen.netz, Vector3(0, 0.1, -7) + o)
		gegner("engel" if i % 3 == 0 else "boden", p + Vector3.UP * (2.0 if i % 3 == 0 else 0.0))
	g._versetzen(Vector3(0, 0.1, -1)); g.kamera_yaw = 0.0
	await warte(1.5); g.set("schutz", 999.0)
	await mess("10gegner")
	var G = load("res://grafik.gd"); printerr("LEIST standard ", G.stufe)
	for i in [3, 2, 1, 0]:
		G.stufe = i; G.anwenden(); await mess(G.NAMEN[i]); await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "g%d.png" % i)
	G.stufe = 3; G.anwenden()
	m.menue.pause_zeigen(); m.menue._einstellungen_zeigen(); await create_timer(0.5, true).timeout; await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + "g4.png")
	quit()
