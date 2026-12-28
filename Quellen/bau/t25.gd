extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(3.5); m = root.get_node("Main"); g = m.get_node("Spielerin"); m.menue._los(); await warte(0.5)
	var G = load("res://grafik.gd"); var alt: int = G.stufe; var c := ConfigFile.new()
	printerr("stufe am Anfang ", alt)
	for i in [0, 1, 2, alt]:
		G.setzen(i); c.load("user://einstellungen.cfg"); printerr("gespeichert ", c.get_value("grafik", "stufe", -1), " bild ", root.scaling_3d_scale)
	var a: float = G.umwelt.ambient_light_energy
	g.ult_ladung = 10; g.ulti(); await warte(2.0); printerr("in ult ", a, " -> ", G.umwelt.ambient_light_energy)
	m._los(); await warte(0.3)
	printerr("neustart ", G.umwelt.ambient_light_energy, " ebenen ", g.modell.find_children("*", "MeshInstance3D", true, false).all(func(x): return x.layers == 1))
	g.ult_ladung = 10; g.ulti(); await warte(6.3); printerr("nach ult ", G.umwelt.ambient_light_energy, " ult_zeit ", g.ult_zeit)
	quit()
