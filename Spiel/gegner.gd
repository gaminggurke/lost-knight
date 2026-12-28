extends "res://laeufer.gd"
## Bodenzombie ("boden") und Zombie-Engel ("engel").

signal gestorben(wer)

const EFFEKTE := preload("res://effekte.gd")
const FUSS := preload("res://fussik.gd")
const FEDER := preload("res://feder.gd")
const TON := preload("res://ton.gd")
const MODELL := {"boden": preload("res://modelle/zombie.glb"), "engel": preload("res://modelle/zombieengel.glb")}
# Laufgeschwindigkeit, bei der die Fuesse der Animation nicht rutschen
const TEMPO_GEHEN := 0.80
const TEMPO_RENNEN := 2.40
enum {KOMMT, JAGT, SCHLAG, GETROFFEN, FAELLT, TOT, WURF, GESPIESST}

static var angreifer := 0 # wie viele gerade zuschlagen, siehe grenze()

var art := "boden"
var spielerin: Node3D
var netz: RID
var leben := 2
var nr := 1 # Welle, bestimmt die Haerte
var feder_pause := 2.0
var kombi := 0
var spiess_platz := 0
var rennt := false
var zustand := KOMMT
var zeit := 0.0
var pause := 0.0
var dran := false
var modell: Node3D
var ap: AnimationPlayer
var fuesse: SkeletonModifier3D
var haut: Array = []
var weg: PackedVector3Array = []
var weg_zeit := 0.0
var geschlagen := false
var betaeubt := 0.45
var von := Vector3.ZERO
var bis := Vector3.ZERO
var kreis := 0.0
var kreis_sinn := 1.0
var anflug := false
var weit_weg := 0.0
var blitz: ShaderMaterial
var blitz_kraft := 0.0
var stoehnen := randf_range(1.0, 9.0)
var umgefallen := false
var skelett: Skeleton3D
var fluegel_knochen := -1
var fluegel_y := 0.0
var fluegel_oben := false

static var glut_shader: Shader
static func _glut() -> Shader:
	if glut_shader == null:
		glut_shader = Shader.new()
		glut_shader.code = """shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
uniform float kraft = 0.0;
void fragment() {
	float rand = pow(clamp(1.0 - dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 1.6);
	ALBEDO = mix(vec3(0.75, 0.05, 0.01), vec3(1.0, 0.50, 0.12), rand) * (0.7 + 1.8 * rand);
	ALPHA = clamp(kraft * (0.10 + 1.1 * rand), 0.0, 1.0);
}"""
	return glut_shader
func _ready() -> void:
	add_to_group("gegner")
	var engel := art == "engel"
	_form(0.27, 1.72, 0.25 if engel else TRITT)
	modell = MODELL[art].instantiate()
	add_child(modell)
	ap = modell.find_children("*", "AnimationPlayer", true, false)[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
	for n in ["idle", "walk", "run", "fly", "fall"]:
		if ap.has_animation(n):
			ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	# Treffer: gluehender Rand statt einer weissen Flaeche
	blitz = ShaderMaterial.new()
	blitz.shader = _glut()
	blitz.set_shader_parameter("kraft", 0.0)
	haut = modell.find_children("*", "MeshInstance3D", true, false)
	if engel:
		skelett = modell.find_children("*", "Skeleton3D", true, false)[0]
		fluegel_knochen = skelett.find_bone("wingR2")
	if not engel:
		var s: Skeleton3D = modell.find_children("*", "Skeleton3D", true, false)[0]
		s.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
		fuesse = FUSS.new()
		fuesse.soll = 0.0
		fuesse.einrichten(self, s)
	kreis = randf() * TAU
	kreis_sinn = 1.0 if randf() < 0.5 else -1.0
	pause = randf_range(0.2, 1.0)

## Kommt aus der Wand: startet dahinter und geht durch das Loch nach vorn
func erscheinen(wand: Vector3, normale: Vector3) -> void:
	von = wand - normale * 0.75
	bis = wand + normale * 1.15
	global_position = von
	modell.rotation.y = atan2(normale.x, normale.z)
	reset_physics_interpolation()
	zustand = KOMMT
	zeit = 0.0
	_spiele("fly" if art == "engel" else "walk", 0.0, 1.3)

func _spiele(n: String, blende := 0.18, tempo := 1.0) -> void:
	if ap.current_animation != n:
		ap.play(n, blende, tempo)
	elif ap.speed_scale != tempo or ap.get_playing_speed() != tempo:
		ap.play(n, blende, tempo)

func lebt() -> bool:
	return zustand != TOT and zustand != FAELLT

func _wechsel(z: int) -> void:
	if dran and z != SCHLAG:
		dran = false
		angreifer -= 1
	zustand = z
	zeit = 0.0

func _exit_tree() -> void:
	if dran:
		dran = false
		angreifer -= 1

func _drehen(r: Vector3, delta: float, tempo := 7.0) -> void:
	if Vector2(r.x, r.z).length() > 0.05:
		modell.rotation.y = lerp_angle(modell.rotation.y, atan2(r.x, r.z), 1.0 - exp(-tempo * delta))

func _abstand_halten() -> Vector3:
	# Gegner und Spielerin schieben sich weich auseinander statt ineinander zu stehen
	var s := Vector3.ZERO
	for g in get_tree().get_nodes_in_group("gegner"):
		if g == self or not g.lebt():
			continue
		var d: Vector3 = global_position - g.global_position
		if art == "boden":
			d.y = 0.0
		var l := d.length()
		if l < 1.1:
			s += (d / l if l > 0.01 else Vector3(randf() - 0.5, 0, randf() - 0.5)) * (1.1 - l) * 2.5
	var p := global_position - spielerin.global_position
	if absf(p.y) < 1.7:
		p.y = 0.0
		if p.length() < 0.85:
			s += p.normalized() * (0.85 - p.length()) * 9.0
	return s

## Leises Stoehnen ab und zu, bei den Engeln dazu der Fluegelschlag
func _laute(delta: float) -> void:
	if zustand == TOT:
		if not umgefallen and (art == "engel" or zeit > 0.55):
			umgefallen = true
			TON.ort("umfallen", global_position, -10.0, 0.9)
		return
	if not lebt():
		return
	stoehnen -= delta
	if stoehnen <= 0.0:
		stoehnen = randf_range(6.0, 14.0)
		TON.ort("zombie", global_position + Vector3.UP * 1.5, -11.0, 1.22 if art == "engel" else 1.0)
	if fluegel_knochen >= 0:
		var y := (skelett.get_bone_global_pose(fluegel_knochen) * Vector3(0, 0.35, 0)).y
		var v := (y - fluegel_y) / maxf(delta, 0.001)
		fluegel_y = y
		if v > 0.3:
			fluegel_oben = true
		elif v < -0.8 and fluegel_oben:
			fluegel_oben = false
			TON.ort("fluegel", global_position + Vector3.UP * 1.3, -7.0, 0.78, 0.09)

func _physics_process(delta: float) -> void:
	zeit += delta
	_laute(delta)
	pause = maxf(0.0, pause - delta)
	if fuesse:
		fuesse.soll = 1.0 if boden and (zustand == JAGT or zustand == SCHLAG or zustand == GETROFFEN) else 0.0
	if blitz_kraft > 0.0:
		blitz_kraft = maxf(0.0, blitz_kraft - delta * 4.5)
		blitz.set_shader_parameter("kraft", blitz_kraft)
		if blitz_kraft == 0.0:
			for h in haut:
				h.material_overlay = null
	match zustand:
		KOMMT:
			var k := clampf((zeit - 0.55) / 1.25, 0.0, 1.0)
			global_position = von.lerp(bis, k)
			if k >= 1.0:
				_wechsel(JAGT)
		JAGT:
			if art == "engel":
				_engel(delta)
			else:
				_zombie(delta)
		SCHLAG:
			_schlag(delta)
		GETROFFEN:
			velocity = velocity.move_toward(Vector3.ZERO, 9.0 * delta)
			_bewegen(delta)
			if zeit >= betaeubt:
				_wechsel(JAGT)
		WURF:
			_wurf(delta)
		GESPIESST:
			# haengt an der Klinge
			var k: Transform3D = spielerin.effekt.klinge.global_transform
			var o := k * Vector3(0, 0.42 + 0.2 * spiess_platz, 0) + Vector3.DOWN * 1.12
			global_position = global_position.lerp(o, 1.0 - exp(-45.0 * delta))
			_drehen(-spielerin.modell.global_basis.z, delta, 20.0)
			if zeit > 1.5:
				toeten(spielerin.modell.global_basis.z, 5.0)
		FAELLT:
			velocity.y -= schwerkraft * delta
			velocity.x *= 1.0 - delta
			velocity.z *= 1.0 - delta
			boden_tasten(delta)
			if boden:
				global_position.y = boden_y
				velocity = Vector3.ZERO
				ap.play("death", 0.08)
				EFFEKTE.stoss(get_parent(), global_position + Vector3.UP * 0.2, Color(0.12, 0.11, 0.12), 24, 2.4, 0.12, false)
				_wechsel(TOT)
			else:
				move_and_slide()
				if global_position.y < -30.0:
					queue_free()
		TOT:
			if art == "boden":
				velocity = velocity.move_toward(Vector3(0, velocity.y, 0), 8.0 * delta)
				if zeit < 2.5:
					if not boden:
						velocity.y -= schwerkraft * delta
					laufen(delta)
			if zeit > 4.0:
				position.y -= delta * 0.35
				if zeit > 5.6:
					queue_free()
	if lebt() and global_position.y < -12.0:
		_sterben(Vector3.ZERO)

func _bewegen(delta: float) -> void:
	if art == "engel":
		move_and_slide()
	else:
		if not boden:
			velocity.y -= schwerkraft * delta
		laufen(delta)

# ---------------------------------------------------------------- Wegsuche
func _wegpunkt(ziel: Vector3, delta: float) -> Vector3:
	weg_zeit -= delta
	if weg_zeit <= 0.0:
		weg_zeit = randf_range(0.25, 0.4)
		weg = NavigationServer3D.map_get_path(netz, global_position, ziel, true)
	while weg.size() > 1 and Vector2(weg[0].x - global_position.x, weg[0].z - global_position.z).length() < 0.35:
		weg.remove_at(0)
	return weg[0] if weg.size() > 0 else ziel

## Weg durch die Luft, auch zwischen den Etagen
func _luftpunkt(ziel: Vector3, delta: float) -> Vector3:
	var m := global_position + Vector3.UP * 1.2
	weg_zeit -= delta
	if weg_zeit <= 0.0 or weg.is_empty():
		weg_zeit = randf_range(0.5, 0.8)
		weg = get_parent().luftweg(m, ziel + Vector3.UP * 1.2)
	while weg.size() > 1 and (weg[0].distance_to(m) < 0.8 or strahl(m, weg[1]).is_empty()):
		weg.remove_at(0)
	return (weg[0] if weg.size() > 0 else ziel + Vector3.UP * 1.2) - Vector3.UP * 1.2

func _zombie(delta: float) -> void:
	var zu := spielerin.global_position - global_position
	var hoehe := zu.y
	zu.y = 0.0
	var d := zu.length()
	# Auf einer anderen Etage kommt er nicht hin: dann bald dort neu aus der Wand
	weit_weg = weit_weg + delta if d > 26.0 or (absf(hoehe) > 6.0 and get_parent().ebene_ok) else 0.0
	var erreichbar: bool = absf(hoehe) < 1.2 and spielerin.lebt()
	if erreichbar and d < (2.5 if rennt else 1.5) and pause <= 0.0 and angreifer < grenze():
		_zuschlagen()
		return
	var halt := 1.15 if pause <= 0.0 and angreifer < grenze() else 1.9
	var r := Vector3.ZERO
	if d > halt and spielerin.lebt():
		var p := _wegpunkt(spielerin.global_position, delta)
		r = p - global_position
		r.y = 0.0
		if r.length() < 0.2 and weg.size() <= 1:
			r = Vector3.ZERO
		r = r.normalized()
	var schnell := rennt and d > 2.2 or d > 9.0
	var tempo := (TEMPO_RENNEN * 1.12 if schnell else 1.15) * hast()
	var ziel := r * tempo + _abstand_halten()
	var flach := Vector3(velocity.x, 0, velocity.z).move_toward(ziel, 9.0 * delta)
	velocity.x = flach.x
	velocity.z = flach.z
	_bewegen(delta)
	_drehen(r if d > 3.0 else zu, delta)
	var v := Vector2(velocity.x, velocity.z).length()
	if v < 0.22:
		_spiele("idle", 0.25)
	elif v < 1.9:
		_spiele("walk", 0.2, snappedf(clampf(v / TEMPO_GEHEN, 0.5, 2.3), 0.1))
	else:
		_spiele("run", 0.2, snappedf(clampf(v / TEMPO_RENNEN, 0.7, 1.9), 0.1))

func _engel(delta: float) -> void:
	var s := spielerin.global_position
	var zu := s - global_position
	var d := zu.length()
	weit_weg = weit_weg + delta if d > 30.0 else 0.0
	feder_pause -= delta
	var ziel: Vector3
	var tempo := 4.6 + 0.2 * minf(nr, 10)
	var frei := strahl(global_position + Vector3.UP * 1.2, s + Vector3.UP * 1.2).is_empty()
	if not frei:
		anflug = false
		ziel = _luftpunkt(s, delta)
	elif anflug or (pause <= 0.0 and angreifer < grenze() and spielerin.lebt()):
		# Sturzflug
		anflug = true
		tempo = minf(8.0 + 0.4 * nr, 12.0)
		ziel = s + Vector3.UP * 0.25 - Vector3(zu.x, 0, zu.z).normalized() * 0.95
		if Vector2(zu.x, zu.z).length() < 1.7 and absf(zu.y + 0.25) < 0.9:
			anflug = false
			if angreifer < grenze():
				kombi = 0
				_zuschlagen()
				return
			pause = 0.4
	elif nr >= 3 and feder_pause <= 0.0 and d > 2.8 and d < 13.0 and spielerin.lebt():
		geschlagen = false
		_wechsel(WURF)
		ap.play("attack", 0.12, 0.95)
		return
	else:
		# Kreist lauernd ueber der Spielerin
		kreis += kreis_sinn * delta * 1.2
		ziel = s + Vector3(cos(kreis) * 3.4, 1.6 + 0.4 * sin(kreis * 2.3), sin(kreis) * 3.4)
		if is_on_wall():
			kreis_sinn = -kreis_sinn
			kreis += kreis_sinn * 0.3
	var w := ziel - global_position
	var soll := w.limit_length(1.0) * tempo + _abstand_halten()
	velocity = velocity.lerp(soll, 1.0 - exp(-(6.5 if anflug else 3.6) * delta))
	move_and_slide()
	# Nicht im Boden schleifen
	var h := strahl(global_position + Vector3.UP * 0.9, global_position + Vector3.DOWN * 0.1)
	if h and h.normal.y > 0.5:
		velocity.y = maxf(velocity.y, 0.8)
	_drehen(zu if frei else w, delta, 7.0)
	modell.rotation.x = lerpf(modell.rotation.x, clampf(velocity.dot(modell.global_basis.z) * 0.06, -0.15, 0.6), 1.0 - exp(-6.0 * delta))
	_spiele("fly", 0.2, 1.7 if anflug else (1.35 if velocity.y > 0.8 else 1.1))

func _wurf(delta: float) -> void:
	velocity = velocity.lerp(Vector3.UP * 0.3 + _abstand_halten(), 1.0 - exp(-5.0 * delta))
	move_and_slide()
	var ziel := spielerin.global_position + Vector3.UP * 1.05
	_drehen(ziel - global_position, delta, 9.0)
	if zeit >= 0.46 and not geschlagen:
		geschlagen = true
		TON.ort("feder_wurf", global_position + Vector3.UP, -6.0)
		var o := global_position + Vector3.UP * 1.25 + modell.global_basis.z * 0.6
		var v := 9.5 + 0.35 * minf(nr, 12)
		ziel += spielerin.velocity * Vector3(1, 0.4, 1) * (o.distance_to(ziel) / v) * 0.5
		var n := 1 if nr < 4 else (2 if nr < 7 else 3)
		for i in n:
			var f := FEDER.new()
			f.spielerin = spielerin
			f.tempo = (ziel - o).normalized().rotated(Vector3.UP, (i - (n - 1) * 0.5) * 0.17) * v
			f.position = o
			get_parent().add_child(f)
	if zeit >= 0.85:
		feder_pause = randf_range(3.0, 6.0) / hast()
		pause = minf(pause, 0.5)
		_wechsel(JAGT)

## Ab hier wird es mit jeder Welle haerter
func hast() -> float:
	return 1.0 + 0.055 * minf(nr - 1, 12)

func grenze() -> int:
	return mini(2 + nr / 3, 6)

func _zuschlagen() -> void:
	if not dran:
		dran = true
		angreifer += 1
	geschlagen = false
	zustand = SCHLAG
	zeit = 0.0
	ap.stop(true)
	ap.play("attack", 0.1, _schlagtempo())
	if randf() < 0.6:
		TON.ort("zombie_wut", global_position + Vector3.UP * 1.5, -9.0, 1.2 if art == "engel" else 1.0)

func _schlagtempo() -> float:
	return (1.15 if art == "engel" else 0.95) * hast()

# ---------------------------------------------------------------- Besondere Attacke der Spielerin
func aufspiessen(wer: Node3D, platz: int) -> bool:
	if not lebt() or zustand == KOMMT and zeit < 0.8:
		return false
	_wechsel(GESPIESST)
	spiess_platz = platz
	collision_mask = 0
	modell.rotation.x = 0.0
	ap.play("hit", 0.05, 0.25)
	if fuesse:
		fuesse.soll = 0.0
	_blitzen()
	EFFEKTE.stoss(get_parent(), global_position + Vector3.UP * 1.1, Color(1.0, 0.7, 0.3), 24, 5.0, 0.05)
	return true

func toeten(r: Vector3, kraft: float) -> void:
	if not lebt() or zustand == KOMMT and zeit < 0.8:
		return
	collision_mask = 1
	leben = 0
	_blitzen()
	EFFEKTE.stoss(get_parent(), global_position + Vector3.UP * 1.1, Color(1.0, 0.62, 0.22), 22, 5.5, 0.05)
	EFFEKTE.stoss(get_parent(), global_position + Vector3.UP * 1.1, Color(0.20, 0.02, 0.03), 16, 3.5, 0.07, false)
	_sterben(r)
	velocity = r * kraft + Vector3.UP * (2.2 if art == "engel" else 0.0)

func _blitzen() -> void:
	blitz_kraft = 1.0
	blitz.set_shader_parameter("kraft", 1.0)
	for h in haut:
		h.material_overlay = blitz
# ---------------------------------------------------------------- Kampf
func _schlag(delta: float) -> void:
	var engel := art == "engel"
	var t := zeit * _schlagtempo()
	var treffer := 0.47 if engel else 0.55
	var ende := 0.85 if engel else 1.0
	var zu := spielerin.global_position - global_position
	if t < treffer - 0.08:
		_drehen(zu, delta, 6.0)
	var vor := modell.global_basis.z
	vor.y = 0.0
	vor = vor.normalized()
	var flach := Vector2(zu.x, zu.z).length()
	var soll := Vector3.ZERO
	if t > treffer - 0.14 and t < treffer + 0.02 and flach > 1.0:
		soll = vor * clampf((flach - 0.95) / 0.15, 0.0, 7.0)
	soll += _abstand_halten() * 0.6
	if engel:
		soll.y = clampf((zu.y + 0.25) * 3.0, -2.0, 2.0) if t < treffer else 0.6
		velocity = velocity.lerp(soll, 1.0 - exp(-9.0 * delta))
	else:
		velocity.x = lerpf(velocity.x, soll.x, 1.0 - exp(-10.0 * delta))
		velocity.z = lerpf(velocity.z, soll.z, 1.0 - exp(-10.0 * delta))
	_bewegen(delta)
	if not geschlagen and t >= treffer:
		geschlagen = true
		var r := Vector3(zu.x, 0, zu.z).normalized()
		if flach < 1.75 and absf(zu.y) < 1.35 and vor.dot(r) > 0.45:
			if spielerin.treffer(global_position) == "geblockt":
				betaeubt = 1.0
				pause = randf_range(0.9, 1.6) / hast()
				velocity = -r * 3.4
				ap.play("hit", 0.06, 0.45)
				_wechsel(GETROFFEN)
				return
	if t >= ende:
		if engel and kombi < 1 + nr / 6 and flach < 2.0 and randf() < 0.30 + 0.04 * nr:
			kombi += 1 # gleich noch ein Hieb
			_zuschlagen()
			return
		pause = (randf_range(0.35, 1.2) if engel else randf_range(0.8, 1.9)) / hast()
		_wechsel(JAGT)

func getroffen(aus: Vector3, zug := Vector3.ZERO, stelle := Vector3.INF, schaden := 1, kraft := 4.6) -> void:
	if not lebt() or zustand == KOMMT and zeit < 0.8:
		return
	leben -= schaden
	var r := global_position - aus
	r.y = 0.0
	r = r.normalized()
	if stelle == Vector3.INF:
		stelle = global_position + Vector3.UP * 1.15
	stelle.y = clampf(stelle.y, global_position.y + 0.8, global_position.y + 1.45)
	if zug == Vector3.ZERO:
		zug = r
	var schwer := schaden > 1
	_blitzen()
	EFFEKTE.schnitt(get_parent(), stelle, zug, 2.5 if schwer else 1.9, 0.26 if schwer else 0.20)
	EFFEKTE.funken(get_parent(), stelle - r * 0.15, (zug * 0.8 + r * 0.5).normalized(), Color(1.0, 0.72, 0.35), 26 if schwer else 15, 11.0 if schwer else 8.0)
	EFFEKTE.spritzer(get_parent(), stelle, (zug + r * 0.6).normalized(), 34 if schwer else 20, 6.5 if schwer else 5.0)
	anflug = false
	if leben <= 0:
		_sterben(r)
		# Der letzte Schlag wirft ihn in Hiebrichtung weg
		velocity = (r * 0.8 + Vector3(zug.x, 0, zug.z) * 0.6).normalized() * kraft * 1.15 + Vector3.UP * velocity.y
		return
	betaeubt = 0.75 if schwer else 0.50
	pause = maxf(pause, 0.5)
	velocity = r * kraft
	ap.stop(true)
	ap.play("hit", 0.03, 0.8 if schwer else 1.0)
	_wechsel(GETROFFEN)
func _sterben(r: Vector3) -> void:
	TON.ort("zombie_tod", global_position + Vector3.UP * 1.4, -6.0, 1.2 if art == "engel" else 1.0)
	TON.ort("seele", global_position + Vector3.UP, -9.0)
	velocity = r * 2.4
	modell.rotation.x = 0.0
	if art == "engel":
		velocity.y = 1.5
		boden = false
		ap.play("fall", 0.12)
		_wechsel(FAELLT)
	else:
		if r != Vector3.ZERO:
			modell.rotation.y = atan2(-r.x, -r.z)
		ap.play("death", 0.06)
		_wechsel(TOT)
	gestorben.emit(self)
