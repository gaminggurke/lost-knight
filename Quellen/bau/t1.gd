extends SceneTree
func _initialize():
	change_scene_to_file("res://main.tscn"); run()
func run():
	await create_timer(3.0).timeout
	var m = root.get_node("Main"); var g = m.get_node("Spielerin")
	print("NACH 3s y=", g.global_position, " boden=", g.boden, " zustand=", g.zustand)
	for luft in [false, true]:
		var gut := 0
		for i in 12:
			var w = m.wellen.wand_finden(luft)
			if not w.is_empty(): gut += 1
			if i == 0: print("WAND ", luft, " ", w)
		print("GEFUNDEN ", gut, "/12")
	await create_timer(9.0).timeout
	for e in get_nodes_in_group("gegner"): print(e.art, " ", e.global_position.snapped(Vector3.ONE*.01), " z=", e.zustand, " ", e.ap.current_animation, " boden=", e.boden)
	print("LEBEN ", g.leben, " welle ", m.wellen.nr)
	quit()
