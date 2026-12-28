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
	var env = m.find_children("*", "WorldEnvironment", true, false)[0].environment
	var so = alle_("DirectionalLight3D")[0]
	env.ssao_enabled = false; await mess("ohne ssao"); env.ssao_enabled = true
	env.glow_enabled = false; await mess("ohne glow"); env.glow_enabled = true
	so.shadow_enabled = false; await mess("ohne schatten"); so.shadow_enabled = true
	root.msaa_3d = Viewport.MSAA_DISABLED; await mess("ohne msaa"); root.msaa_3d = Viewport.MSAA_4X; await mess("msaa4"); root.msaa_3d = Viewport.MSAA_2X
	root.scaling_3d_scale = 0.67; await mess("scale .67"); root.scaling_3d_scale = 1.0
	root.mesh_lod_threshold = 4.0; await mess("lod4"); root.mesh_lod_threshold = 1.0
	env.ssao_enabled = false; so.shadow_enabled = false; root.msaa_3d = Viewport.MSAA_DISABLED; env.glow_enabled = false; root.scaling_3d_scale = 0.67; await mess("alles niedrig")
	env.ssao_enabled = true; so.shadow_enabled = true; root.msaa_3d = Viewport.MSAA_2X; env.glow_enabled = true; root.scaling_3d_scale = 1.0
	g.ult_ladung = 10; g.ulti(); await mess("ult", 4.5)
	quit()
