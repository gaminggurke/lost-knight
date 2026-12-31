extends Node3D
## Startet die Wellen und sucht freie Wandstellen fuer die schwarzen Loecher.

const TON := preload("res://ton.gd")
const GEGNER := preload("res://gegner.gd")
const LOCH := preload("res://loch.gd")
const ZUGLEICH := 12

signal welle_beginnt(nr)
signal anzahl(n)
signal geschafft(nr)

var spielerin: Node3D
var netz: RID
var nr := 0
var offen: Array = [] # noch nicht erschienene Gegner
var am_leben: Array = []
var naechster := 0.0
var pause := 4.0
var laeuft := true
var loecher: Array = []

func neu() -> void:
	for g in get_tree().get_nodes_in_group("gegner") + get_tree().get_nodes_in_group("federn"):
		g.queue_free()
	am_leben.clear()
	offen.clear()
	nr = 0
	pause = 4.0
	laeuft = true
	anzahl.emit(0)

static func plan(n: int) -> Array:
	# Welle 1 nur Bodenzombies, ab Welle 2 kommen Engel dazu
	var b := mini(3 + n, 16)
	var e := mini(n - 1, 12)
	var l: Array = []
	for i in b: l.append("boden")
	for i in e: l.append("engel")
	l.shuffle()
	return l

func _physics_process(delta: float) -> void:
	if not laeuft:
		return
	if offen.is_empty() and am_leben.is_empty():
		pause -= delta
		if pause <= 0.0:
			nr += 1
			offen = plan(nr)
			naechster = 1.2
			welle_beginnt.emit(nr)
			anzahl.emit(offen.size())
		return
	var boden_punkt := NavigationServer3D.map_get_closest_point(netz, spielerin.global_position)
	ebene_ok = spielerin.boden and boden_punkt.distance_to(spielerin.global_position) < 1.5
	naechster -= delta
	if naechster <= 0.0 and not offen.is_empty() and am_leben.size() < mini(ZUGLEICH, 4 + nr):
		if erscheinen(offen[0]):
			offen.pop_front()
			naechster = randf_range(0.7, 1.7) / (1.0 + 0.08 * nr)
		else:
			naechster = 0.25
	# Wer zu weit zurueckbleibt, kommt in der Naehe neu aus der Wand
	for g in am_leben:
		if g.weit_weg > 5.0:
			am_leben.erase(g)
			offen.append(g.art)
			g.queue_free()
			break

func erscheinen(art: String) -> bool:
	var w := wand_finden(art == "engel")
	if w.is_empty():
		return false
	var l := LOCH.new()
	add_child(l)
	l.global_transform = Transform3D(Basis.looking_at(-w.normale, Vector3.UP), w.mitte + w.normale * 0.03)
	l.reset_physics_interpolation()
	TON.ort("portal_auf", l.global_position, -3.0)
	loecher.append(l)
	var g := GEGNER.new()
	g.art = art
	g.spielerin = spielerin
	g.netz = netz
	g.nr = nr
	g.leben = 2 + (1 if nr >= 5 else 0) + (1 if nr >= 9 else 0)
	g.rennt = randf() < clampf(0.2 + (nr - 1) * 0.2, 0.0, 0.9)
	add_child(g)
	g.erscheinen(w.fuss, w.normale)
	g.gestorben.connect(_gestorben)
	am_leben.append(g)
	get_tree().create_timer(2.1, false).timeout.connect(func():
		loecher.erase(l)
		if is_instance_valid(l):
			l.schliessen())
	return true

func _gestorben(g) -> void:
	spielerin.kill()
	am_leben.erase(g)
	anzahl.emit(am_leben.size() + offen.size())
	if am_leben.is_empty() and offen.is_empty():
		pause = 5.0
		geschafft.emit(nr)

func _strahl(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))

## Sucht rund um die Spielerin eine glatte Wand mit Platz davor
func wand_finden(luft: bool) -> Dictionary:
	var s := spielerin.global_position
	var mitte := NavigationServer3D.map_get_closest_point(netz, s)
	var blick: Vector3 = -spielerin.kamera.global_basis.z
	var bestes := {}
	var wert := -INF
	for versuch in 70:
		var w := randf() * TAU
		var p := NavigationServer3D.map_get_closest_point(netz, mitte + Vector3(cos(w), 0, sin(w)) * randf_range(3.0, 13.0))
		if p.distance_to(s) < 3.5:
			continue
		var h := randf_range(2.3, 3.6) if luft else 1.0
		var a := randf() * TAU
		var o := p + Vector3.UP * h
		if luft and not _strahl(p + Vector3.UP * 0.3, o + Vector3.UP * 1.0).is_empty():
			continue
		var t := _strahl(o, o + Vector3(cos(a), 0, sin(a)) * 7.0)
		if t.is_empty() or absf(t.normal.y) > 0.25:
			continue
		var n := Vector3(t.normal.x, 0, t.normal.z).normalized()
		var glatt := _glatt(t.position, n, not luft)
		if glatt < 0.0 or glatt > (0.12 if versuch < 45 else 0.28):
			continue
		var m: Vector3 = t.position + n * glatt
		var vor := m + n * 1.15
		var fuss := m
		if luft:
			fuss.y = m.y - 1.15
			var k := NavigationServer3D.map_get_closest_point(netz, vor)
			if Vector2(k.x - vor.x, k.z - vor.z).length() > 0.8:
				continue
		else:
			var b := _strahl(vor, vor + Vector3.DOWN * 1.6)
			if b.is_empty() or b.normal.y < 0.7:
				continue
			fuss.y = b.position.y
			m.y = fuss.y + 1.0
			var k := NavigationServer3D.map_get_closest_point(netz, b.position)
			if Vector2(k.x - vor.x, k.z - vor.z).length() > 0.3 or absf(k.y - b.position.y) > 0.4:
				continue
		if vor.distance_to(s) < 3.0:
			continue
		var eng := false
		for l in loecher:
			if is_instance_valid(l) and l.global_position.distance_to(m) < 2.6:
				eng = true
		if eng:
			continue
		# Am liebsten sichtbar und in Blickrichtung
		var q := randf() * 0.6 - glatt * 2.0
		var zu := m - s
		if _strahl(s + Vector3.UP * 1.5, m + n * 0.15).is_empty():
			q += 1.0
		q += 0.8 * blick.dot(zu.normalized()) - absf(zu.length() - 7.5) * 0.06
		if q > wert:
			wert = q
			bestes = {"mitte": m, "normale": n, "fuss": fuss}
	return bestes

## Unebenheit der Wand im Bereich des Lochs, -1 wenn dort keine Wand ist
func _glatt(p: Vector3, n: Vector3, am_boden: bool) -> float:
	var x := Vector3.UP.cross(n)
	var vorn := 0.0
	for k in 9:
		var a := TAU * k / 8.0
		var o := Vector3.ZERO if k == 8 else x * cos(a) * 1.05 + Vector3.UP * sin(a) * (1.0 if sin(a) > 0.0 or not am_boden else 0.7)
		var h := _strahl(p + o + n * 0.9, p + o - n * 0.5)
		if h.is_empty():
			return -1.0
		var tiefe: float = 0.9 - (p + o + n * 0.9).distance_to(h.position)
		if tiefe < -0.15:
			return -1.0
		vorn = maxf(vorn, maxf(absf(tiefe), 0.0))
	return vorn

# ---------------------------------------------------------------- Flugwege
const RASTER := 3.0
var LUFT_VON := Vector3(-4, 1.7, -40) # vom Main je Karte gesetzt
var LUFT_ZAHL := Vector3i(13, 8, 22)
var luft := AStar3D.new()
var luft_fertig := false
var ebene_ok := true # steht die Spielerin auf einer Flaeche, die Zombies erreichen koennen?

## Grobes Gitter aus freien Punkten in der Luft, einmal beim Laden berechnet
func luftnetz_bauen() -> void:
	luft.clear()
	luft_fertig = false
	var raum := get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var k := SphereShape3D.new()
	k.radius = 0.5
	q.shape = k
	q.collision_mask = 1
	var id := func(x, y, z): return x + LUFT_ZAHL.x * (y + LUFT_ZAHL.y * z)
	for z in LUFT_ZAHL.z:
		for y in LUFT_ZAHL.y:
			for x in LUFT_ZAHL.x:
				var p := LUFT_VON + Vector3(x, y, z) * RASTER
				q.transform = Transform3D(Basis.IDENTITY, p)
				if not raum.intersect_shape(q, 1).is_empty():
					continue
				luft.add_point(id.call(x, y, z), p)
				for d in [Vector3i(-1, 0, 0), Vector3i(0, -1, 0), Vector3i(0, 0, -1), Vector3i(-1, -1, 0), Vector3i(1, -1, 0), Vector3i(0, -1, -1), Vector3i(0, 1, -1), Vector3i(-1, 0, -1), Vector3i(1, 0, -1)]:
					var n: Vector3i = Vector3i(x, y, z) + d
					if n.x < 0 or n.y < 0 or n.z < 0 or n.x >= LUFT_ZAHL.x or n.y >= LUFT_ZAHL.y:
						continue
					var j: int = id.call(n.x, n.y, n.z)
					if luft.has_point(j) and _strahl(p, luft.get_point_position(j)).is_empty():
						luft.connect_points(id.call(x, y, z), j)
		if z % 2 == 1:
			await get_tree().physics_frame
	luft_fertig = true

func _luft_naechster(p: Vector3) -> int:
	# Naechster Gitterpunkt, der von hier aus wirklich frei zu sehen ist
	var bester := -1
	var wert := INF
	var m := ((p - LUFT_VON) / RASTER).round()
	for dz in range(-1, 2):
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var n: Vector3i = Vector3i(m) + Vector3i(dx, dy, dz)
				if n.x < 0 or n.y < 0 or n.z < 0 or n.x >= LUFT_ZAHL.x or n.y >= LUFT_ZAHL.y or n.z >= LUFT_ZAHL.z:
					continue
				var j := n.x + LUFT_ZAHL.x * (n.y + LUFT_ZAHL.y * n.z)
				if not luft.has_point(j):
					continue
				var o := luft.get_point_position(j)
				var w := o.distance_squared_to(p)
				if w < wert and luft.get_point_connections(j).size() > 0 and _strahl(p, o).is_empty():
					wert = w
					bester = j
	return bester

func luftweg(von: Vector3, nach: Vector3) -> PackedVector3Array:
	if not luft_fertig:
		return PackedVector3Array()
	var a := _luft_naechster(von)
	var b := _luft_naechster(nach)
	if a < 0 or b < 0:
		return PackedVector3Array()
	var w := luft.get_point_path(a, b, true)
	w.append(nach)
	return w
