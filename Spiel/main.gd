extends Node3D
## Laedt die Karte, macht sie fest (Kollision) und setzt Licht und Stimmung.

const TON := preload("res://ton.gd")
const GRAFIK := preload("res://grafik.gd")
const START := Vector3(0, 0.1, 0)
# Warme Lampen im Hof
const LAMPEN: Array[Vector3] = [
	Vector3(-3.2, 3.2, 2), Vector3(3.2, 3.2, -10), Vector3(0, 3.4, -26),
	Vector3(-16, 3.2, 18), Vector3(18, 3.2, 18), Vector3(9.5, 21, 15.5), Vector3(19, 21, 15.5)]
# Hier liegen die Herzen (Hoehe wird auf den Boden gesetzt)
const HERZEN: Array[Vector3] = [
	Vector3(-1, 0, -27), Vector3(27, 0, -12), Vector3(10.5, 2, 15), Vector3(14.5, 16.8, 16.5)]
# Karten: Ruinen (mit Obergeschoss) oder Whitechapel (Strasse, Licht aus karte2.gd)
const KARTEN_DATEN := {
	"ruinen": {"name": "Ruinen", "modell": "res://modelle/karte.glb", "start": Vector3(0, 0.1, 0), "netz": "res://modelle/laufnetz.res", "luft_von": Vector3(-4, 1.7, -40), "luft_zahl": Vector3i(13, 8, 22), "ohne": []},
	"whitechapel": {"name": "Whitechapel", "modell": "res://modelle/karte2/karte2.gltf", "start": Vector3(8, 0.1, 46), "netz": "res://modelle/laufnetz2.res", "luft_von": Vector3(-2, 1.7, 7), "luft_zahl": Vector3i(13, 8, 25), "ohne": ["baum-arbre", "Leaves", "3td_Africa", "zeppelin", "aussenboden"]},
}
var karte_name := "ruinen"
var karten_teile: Array = []
var gebiet: NavigationRegion3D

var wellen: Node3D
var hud: CanvasLayer
var herzen: Array = []
var menue: CanvasLayer
var menue_kamera: Camera3D
var erster_start := true

func _ready() -> void:
	add_child(TON.new())
	var c := ConfigFile.new()
	if c.load(GRAFIK.DATEI) == OK:
		var gespeichert := String(c.get_value("spiel", "karte", "ruinen"))
		if KARTEN_DATEN.has(gespeichert):
			karte_name = gespeichert
	_karte_bauen(karte_name)
	$Spielerin.start(KARTEN_DATEN[karte_name].start)
	_spiel()

func _spiel() -> void:
	var karte_netz := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(karte_netz, 0.12)
	NavigationServer3D.map_set_cell_height(karte_netz, 0.08)
	gebiet = NavigationRegion3D.new()
	gebiet.navigation_mesh = load(KARTEN_DATEN[karte_name].netz)
	add_child(gebiet)
	hud = preload("res://hud.gd").new()
	hud.spielerin = $Spielerin
	add_child(hud)
	wellen = preload("res://wellen.gd").new()
	wellen.spielerin = $Spielerin
	wellen.netz = karte_netz
	add_child(wellen)
	wellen.welle_beginnt.connect(func(n):
		TON.spiel("welle", -4.0, 1.0, 0.0)
		hud.welle_text = "Welle %d" % n
		hud.melden("Welle %d" % n, "Jetzt kommen auch Zombie-Engel aus der Luft!" if n == 2 else ""))
	wellen.anzahl.connect(func(n): hud.gegner_zahl = n)
	wellen.geschafft.connect(func(_n): TON.spiel("geschafft", -7.0, 1.0, 0.0))
	wellen.geschafft.connect(func(n): hud.melden("Welle %d geschafft" % n, "Gleich geht es weiter"))
	$Spielerin.verletzt.connect(func(): hud.puls = 1.0)
	$Spielerin.gestorben.connect(_verloren)
	wellen.laeuft = false
	hud.visible = false
	menue = preload("res://menue.gd").new()
	menue.hud = hud
	add_child(menue)
	menue.spielen.connect(_los)
	menue.hauptmenue.connect(_hauptmenue)
	menue.karte_umschalten.connect(_karte_umschalten)
	if OS.has_feature("mobile") or OS.get_environment("LK_TOUCH") == "1":
		var t := preload("res://touch.gd").new()
		t.spielerin = $Spielerin
		t.menue = menue
		t.hud = hud
		add_child(t)
	menue_kamera = Camera3D.new()
	menue_kamera.fov = 42
	menue_kamera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(menue_kamera)
	_hauptmenue()
	menue.start_zeigen()
	# Kurz warten, bis das Laufnetz benutzbar ist
	for i in 240:
		await get_tree().physics_frame
		if NavigationServer3D.map_get_iteration_id(karte_netz) > 0 and NavigationServer3D.map_get_closest_point(karte_netz, $Spielerin.global_position).distance_to($Spielerin.global_position) < 1.0:
			break
	_wellen_gitter(karte_name)
	wellen.luftnetz_bauen()
	for p in _herzen_punkte():
		var h := preload("res://herz.gd").new()
		h.spielerin = $Spielerin
		add_child(h)
		h.global_position = NavigationServer3D.map_get_closest_point(karte_netz, p)
		h.reset_physics_interpolation()
		herzen.append(h)

## Feinere Oberflaechen: Normal- und Rauheitskarten (aus karte_maps.sh), Metall glaenzt
const FLAECHEN := {
	"Tiles_Concrete_Worn": ["boden", 0.9],
	"ConcretePlanksWorn_00": ["wand", 0.5],
	"ConcreteDirty": ["dreck", 0.9],
}

func _oberflaechen(karte: Node3D) -> void:
	for x: MeshInstance3D in karte.find_children("*", "MeshInstance3D", true, false):
		for i in x.mesh.get_surface_count():
			var s := x.mesh.surface_get_material(i) as StandardMaterial3D
			if s == null:
				continue
			s.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			if FLAECHEN.has(s.resource_name):
				var f: Array = FLAECHEN[s.resource_name]
				s.normal_enabled = true
				s.normal_texture = load("res://modelle/karte_N_%s.png" % f[0])
				s.normal_scale = f[1]
				s.roughness_texture = load("res://modelle/karte_R_%s.png" % f[0])
				s.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GRAYSCALE
				s.roughness = 1.0
			elif s.resource_name.begins_with("RustPlates"):
				s.metallic = 0.55
				s.roughness = 0.5

## Verdecker: grosse Waende und Boeden der Karte. Was dahinter liegt, zeichnet Godot nicht.
## (Die Karte ist dafuer in Kacheln zerlegt, siehe Quellen/bau/karte_teilen.py)
func _verdecker(karte: Node3D):
	# Auf Handys (ARM) stuerzt das Verdecken in Godot ab, dort nur Blickfeld-Ausblenden ueber die Kacheln
	if OS.has_feature("mobile"):
		get_viewport().use_occlusion_culling = false
		return null
	var punkte := PackedVector3Array()
	var ecken := PackedInt32Array()
	for m: MeshInstance3D in karte.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i) as BaseMaterial3D
			if mat and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue
			var a := m.mesh.surface_get_arrays(i)
			var v: PackedVector3Array = m.global_transform * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array(range(v.size()))
			for t in range(0, idx.size(), 3):
				var p0 := v[idx[t]]
				var p1 := v[idx[t + 1]]
				var p2 := v[idx[t + 2]]
				# nur grosse Flaechen, kleine Teile verdecken kaum etwas und kosten nur Zeit
				if (p1 - p0).cross(p2 - p0).length() < 1.2:
					continue
				var n := punkte.size()
				punkte.append_array([p0, p1, p2])
				ecken.append_array([n, n + 1, n + 2])
	var o := ArrayOccluder3D.new()
	o.set_arrays(punkte, ecken)
	var oi := OccluderInstance3D.new()
	oi.occluder = o
	add_child(oi)
	print("Verdecker: ", ecken.size() / 3, " Dreiecke")
	return oi

func _kollision(karte: Node3D, ohne: Array) -> StaticBody3D:
	# Punkte in Weltkoordinaten umrechnen: Die Physik vertraegt keine skalierten Koerper.
	var koerper := StaticBody3D.new()
	add_child(koerper)
	for m: MeshInstance3D in karte.find_children("*", "MeshInstance3D", true, false):
		if ohne.any(func(n: String) -> bool: return String(m.name).begins_with(n)):
			continue
		var punkte := m.global_transform * m.mesh.get_faces()
		if punkte.is_empty():
			continue
		var form := ConcavePolygonShape3D.new()
		form.backface_collision = true
		form.set_faces(punkte)
		var c := CollisionShape3D.new()
		c.shape = form
		koerper.add_child(c)
	return koerper

func _licht() -> Node3D:
	GRAFIK.schatten_stufen = 4
	var licht := Node3D.new()
	licht.name = "Kartenlicht"
	add_child(licht)
	var hinter := preload("res://hintergrund.gd")
	licht.add_child(hinter.new())
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	e.sky = hinter.himmel()
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.9
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.15
	e.ssao_enabled = true
	e.glow_enabled = true
	e.glow_intensity = 0.5
	e.fog_enabled = true
	e.fog_light_color = Color(0.60, 0.64, 0.66)
	e.fog_density = 0.003
	e.fog_sky_affect = 0.0
	var we := WorldEnvironment.new()
	we.environment = e
	licht.add_child(we)
	var sonne := DirectionalLight3D.new()
	sonne.rotation_degrees = Vector3(-58, 35, 0)
	sonne.light_color = Color(1.0, 0.93, 0.82)
	sonne.light_energy = 1.5
	sonne.shadow_enabled = true
	sonne.directional_shadow_max_distance = 60.0
	licht.add_child(sonne)
	# Spiegelungen der Umgebung (einmal aufgenommen)
	var probe := ReflectionProbe.new()
	probe.size = Vector3(90, 50, 90)
	probe.position = Vector3(5, 8, 0)
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.max_distance = 120.0
	probe.intensity = 0.8
	licht.add_child(probe)
	GRAFIK.einrichten(get_viewport(), e, sonne)
	for p in LAMPEN:
		var l := OmniLight3D.new()
		l.position = p
		l.light_color = Color(1.0, 0.86, 0.62)
		l.light_energy = 2.5
		l.omni_range = 11.0
		licht.add_child(l)
	return licht

func _karte_bauen(nm: String) -> void:
	for t in karten_teile:
		if is_instance_valid(t):
			t.get_parent().remove_child(t)
			t.queue_free()
	karten_teile.clear()
	var d: Dictionary = KARTEN_DATEN[nm]
	_feld_setzen(nm)
	var karte: Node3D = load(d.modell).instantiate()
	karte.name = "Karte"
	add_child(karte)
	karten_teile.append(karte)
	if nm == "ruinen":
		_oberflaechen(karte)
		preload("res://obergeschoss.gd").bauen(karte)
	karten_teile.append(_kollision(karte, d.ohne))
	var v: Node = _verdecker(karte)
	if v:
		karten_teile.append(v)
	if nm == "ruinen":
		karten_teile.append(_licht())
	else:
		var l: Node = preload("res://karte2.gd").new()
		l.name = "Kartenlicht"
		l.set("karte", karte)
		add_child(l)
		karten_teile.append(l)

## Unsichtbare Grenze fuer die Spielerin: Ruinen fest, Whitechapel = Hochebene (Strasse, Haeuser) plus 5 m Luft
func _feld_setzen(nm: String) -> void:
	var S := preload("res://spielerin.gd")
	if nm == "ruinen":
		S.FELD_MIN = Vector3(-5, 0, -41)
		S.FELD_MAX = Vector3(34, 0, 20.5)
		return
	var lo := Vector2(INF, INF)
	var hi := -lo
	for p: Vector2 in preload("res://karte2_feld.gd").PLATEAU:
		lo = lo.min(p)
		hi = hi.max(p)
	S.FELD_MIN = Vector3(lo.x - 5.0, 0, lo.y - 5.0)
	S.FELD_MAX = Vector3(hi.x + 5.0, 0, hi.y + 5.0)
	print("FELD ", nm, " ", S.FELD_MIN, " bis ", S.FELD_MAX)

func _herzen_punkte() -> Array:
	if karte_name == "whitechapel":
		return [Vector3(2.6, 0.15, 60.5), Vector3(12.4, 0.07, 30.9), Vector3(20.4, 0.15, 49.1), Vector3(12.4, 0.07, 17.4)]
	return HERZEN

func _wellen_gitter(nm: String) -> void:
	wellen.LUFT_VON = KARTEN_DATEN[nm].luft_von
	wellen.LUFT_ZAHL = KARTEN_DATEN[nm].luft_zahl

func _karte_umschalten() -> void:
	var neu: String = "whitechapel" if karte_name == "ruinen" else "ruinen"
	karte_name = neu
	var c := ConfigFile.new()
	c.load(GRAFIK.DATEI)
	c.set_value("spiel", "karte", neu)
	c.save(GRAFIK.DATEI)
	_karte_bauen(neu)
	gebiet.navigation_mesh = load(KARTEN_DATEN[neu].netz)
	$Spielerin.start(KARTEN_DATEN[neu].start)
	_zuruecksetzen()
	wellen.laeuft = false
	await get_tree().physics_frame
	await get_tree().physics_frame
	var hp := _herzen_punkte()
	for i in mini(herzen.size(), hp.size()):
		herzen[i].global_position = NavigationServer3D.map_get_closest_point(get_world_3d().navigation_map, hp[i])
		herzen[i].reset_physics_interpolation()
	_wellen_gitter(neu)
	await wellen.luftnetz_bauen()
	if menue and menue.zustand == menue.START:
		menue.start_zeigen()

func _hinweis() -> void:
	var c := CanvasLayer.new()
	add_child(c)
	var t := Label.new()
	t.text = "W A S D  laufen    Shift  schnell    Leertaste  springen, halten: fliegen    Linksklick  Angriff    Rechtsklick  Schild    E  besondere Attacke    Q  Ult    Esc  Maus frei    F11  Vollbild"
	if OS.has_feature("mobile") or OS.get_environment("LK_TOUCH") == "1":
		t.text = "Links ziehen: laufen (ganz raus = rennen)    Rechts wischen: Kamera    Sprung halten: fliegen"
	t.position = Vector2(20, 14)
	t.add_theme_font_size_override("font_size", 18)
	t.add_theme_color_override("font_outline_color", Color.BLACK)
	t.add_theme_constant_override("outline_size", 6)
	c.add_child(t)
	var tw := create_tween()
	tw.tween_interval(12.0)
	tw.tween_property(t, "modulate:a", 0.0, 2.0)

# ---------------------------------------------------------------- Ablauf
func _zuruecksetzen() -> void:
	TON.stille()
	hud.ausblenden()
	hud.welle_text = ""
	hud.puls = 0.0
	$Spielerin.neu_anfangen()
	for h in herzen:
		h.neu()
	wellen.neu()

func _hauptmenue() -> void:
	_zuruecksetzen()
	TON.musik("musik_menue")
	wellen.laeuft = false
	hud.visible = false
	$Spielerin.steuerbar = false
	$Spielerin.modell.rotation.y = 0.35
	menue_kamera.make_current()

func _los() -> void:
	_zuruecksetzen()
	TON.musik("musik_kampf")
	hud.visible = true
	$Spielerin.steuerbar = true
	$Spielerin.kamera_yaw = 0.0
	$Spielerin.kamera_pitch = -0.15
	$Spielerin.kamera.make_current()
	hud.melden("Mach dich bereit")
	if erster_start:
		erster_start = false
		_hinweis()

func _verloren() -> void:
	wellen.laeuft = false
	var sturz: bool = $Spielerin.abgestuerzt
	await get_tree().create_timer(1.8 if sturz else 2.4, false).timeout
	if not $Spielerin.lebt() and menue.zustand == menue.SPIEL:
		TON.musik("musik_menue")
		menue.ende_zeigen("Du bist in den Abgrund gestürzt." if sturz else "", wellen.nr)

func _process(_delta: float) -> void:
	if menue_kamera and menue_kamera.current:
		# Langsame Fahrt vor der Figur, sie steht dabei rechts im Bild
		var t := Time.get_ticks_msec() * 0.001
		var w := 0.35 + 0.22 * sin(t * 0.18)
		var m: Vector3 = $Spielerin.global_position + Vector3.UP * 0.98
		menue_kamera.global_position = m + Vector3(sin(w), 0.10 + 0.05 * sin(t * 0.23), cos(w)) * 3.3
		menue_kamera.look_at(m)
		menue_kamera.global_position -= menue_kamera.global_basis.x * 0.75
