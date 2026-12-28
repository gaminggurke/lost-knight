extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
var zaehl := {}
func bild(n): await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(W + n + ".png")
func horch(sek):
	var t0 := Time.get_ticks_msec(); var mp := -99.0; var alt = m.get_children().filter(func(x): return "zuletzt" in x)[0]; var z = alt.zuletzt.duplicate(); var viel := 0
	while Time.get_ticks_msec() - t0 < sek * 1000:
		await process_frame
		mp = maxf(mp, AudioServer.get_bus_peak_volume_left_db(0, 0)); viel = maxi(viel, alt.flach.filter(func(p): return p.playing).size() + alt.raum.filter(func(p): return p.playing).size())
		for k in alt.zuletzt:
			if alt.zuletzt[k] != z.get(k, -1): zaehl[k] = zaehl.get(k, 0) + 1; z[k] = alt.zuletzt[k]
	printerr("HOER ", zaehl, " spitze ", snappedf(mp, .1), " stimmen ", viel, " musik ", alt.stueck, " ", alt.band.map(func(b): return [b.playing, snappedf(b.volume_db, .1)])); zaehl = {}
func run():
	await warte(3.5); m = root.get_node("Main"); g = m.get_node("Spielerin")
	await horch(1.0); await bild("m0"); m.menue._einstellungen_zeigen(); await warte(0.4); await bild("m1")
	var ton = m.get_children().filter(func(x): return "zuletzt" in x)[0]
	printerr("TOENE ", ton.toene.size(), " laut ", ton.laut)
	m.menue._los(); await warte(1.0); g.schutz = 999.0
	printerr("-- welle"); await horch(9.0)
	printerr("-- kombo"); for i in 3: g.angreifen(); await horch(0.55)
	await warte(0.6); printerr("-- flug"); taste(KEY_SPACE, true); await horch(4.0); taste(KEY_SPACE, false); await horch(1.8)
	printerr("-- laufen"); taste(KEY_W, true); await horch(1.5); taste(KEY_W, false)
	printerr("-- E"); g.spezial_pause = 0.0; g.besondere_attacke(); await horch(2.5)
	printerr("-- Q"); g.ult_ladung = 10; g.ulti(); await horch(6.5)
	printerr("-- treffer"); g.schutz = 0.0; g.treffer(g.global_position + Vector3(0,0,1)); await horch(0.5)
	m.menue.pause_zeigen(); await warte(0.7); await bild("m2"); await horch(0.3); m.menue.weiter(); await warte(0.6)
	g.schutz = 0.0; g.leben = 1; g.treffer(g.global_position + Vector3(0,0,1)); await horch(4.5)
	quit()
