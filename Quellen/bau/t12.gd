extends "/var/home/cornichon/Downloads/minigame/Quellen/bau/t11.gd"
func run():
	await warte(3.5)
	m = root.get_node("Main"); g = m.get_node("Spielerin"); await foto("b_0"); m.menue._los(); m.wellen.laeuft = false; m.hud.visible = false; m.hud.ausblenden()
	await foto("b_1", Vector3(14, 19, 12), Vector3(14, 17, -30)); await foto("b_2", Vector3(4, 14, -5), Vector3(-60, 12, -40)); await foto("b_3", Vector3(13, 6, -8), Vector3(30, -6, -8))
	await foto("b_4", Vector3(13, 23, -25), Vector3(14, 14, 30)); await foto("b_5", Vector3(31, 12, -10), Vector3(90, 8, 10)); await foto("b_6", Vector3(10, 8, 5), Vector3(12, -20, -8)); await foto("b_7", Vector3(2, 1.8, 2), Vector3(20, 6, -14)); await foto("b_8", Vector3(13, 22, 0), Vector3(-40, 60, -50))
	quit()