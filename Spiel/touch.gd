extends CanvasLayer
## Touch-Steuerung fuers Handy: links Joystick (ganz nach vorn = rennen), rechts Kamera wischen,
## Knoepfe fuer Hieb, Sprung, Block, Spezial, Ult und Pause.

var spielerin: Node
var menue: CanvasLayer
var hud: CanvasLayer
var flaeche: Control
var schrift: Font

var stick_finger := -1
var stick_mitte := Vector2.ZERO
var stick_pos := Vector2.ZERO
var kamera_finger := -1
var knopf_finger := {} # finger -> knopfname
var gedrueckt := {} # Tastencode -> bool
const STICK_R := 110.0
const DREH := 0.0055

func _ready() -> void:
	layer = 5
	schrift = ThemeDB.fallback_font
	flaeche = Control.new()
	flaeche.set_anchors_preset(Control.PRESET_FULL_RECT)
	flaeche.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flaeche.draw.connect(_malen)
	add_child(flaeche)
	spielerin.touch_aktiv = true

func _knoepfe() -> Dictionary:
	var b := get_viewport().get_visible_rect().size
	return {
		"hieb": [Vector2(b.x - 170, b.y - 185), 92.0, "Hieb"],
		"sprung": [Vector2(b.x - 370, b.y - 125), 68.0, "Sprung"],
		"block": [Vector2(b.x - 150, b.y - 400), 66.0, "Block"],
		"spezial": [Vector2(b.x - 340, b.y - 320), 64.0, "Spezial"],
		"ult": [Vector2(b.x - 535, b.y - 125), 60.0, "Ult"],
		"pause": [Vector2(b.x - 70, 165), 40.0, "II"],
	}

func _taste(k: Key, an: bool) -> void:
	if gedrueckt.get(k, false) == an:
		return
	gedrueckt[k] = an
	var e := InputEventKey.new()
	e.keycode = k
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)

func _alles_los() -> void:
	for k in gedrueckt.keys():
		_taste(k, false)
	stick_finger = -1
	kamera_finger = -1
	knopf_finger.clear()
	if spielerin:
		spielerin.touch_block = false

func _process(_d: float) -> void:
	var an: bool = hud.visible and not menue.visible
	if an != visible:
		visible = an
		if not an:
			_alles_los()
	if visible:
		flaeche.queue_redraw()

func _knopf(name: String, an: bool) -> void:
	match name:
		"hieb":
			if an: spielerin.angreifen()
		"sprung":
			_taste(KEY_SPACE, an)
		"block":
			spielerin.touch_block = an
		"spezial":
			if an: spielerin.besondere_attacke()
		"ult":
			if an: spielerin.ulti()
		"pause":
			if an:
				_alles_los()
				menue.pause_zeigen()

func _stick() -> void:
	var v := (stick_pos - stick_mitte) / STICK_R
	if stick_finger < 0:
		v = Vector2.ZERO
	var s := 0.35
	_taste(KEY_W, v.y < -s)
	_taste(KEY_S, v.y > s)
	_taste(KEY_A, v.x < -s)
	_taste(KEY_D, v.x > s)
	_taste(KEY_SHIFT, v.length() > 0.85)

func _input(ev: InputEvent) -> void:
	if not visible or spielerin == null or not spielerin.steuerbar:
		return
	if ev is InputEventScreenTouch:
		var b := get_viewport().get_visible_rect().size
		if ev.pressed:
			for n in _knoepfe():
				var k = _knoepfe()[n]
				if ev.position.distance_to(k[0]) < k[1] * 1.15:
					knopf_finger[ev.index] = n
					_knopf(n, true)
					get_viewport().set_input_as_handled()
					return
			if ev.position.x < b.x * 0.42 and stick_finger < 0:
				stick_finger = ev.index
				stick_mitte = ev.position
				stick_pos = ev.position
				_stick()
			elif kamera_finger < 0:
				kamera_finger = ev.index
		else:
			if knopf_finger.has(ev.index):
				_knopf(knopf_finger[ev.index], false)
				knopf_finger.erase(ev.index)
			if ev.index == stick_finger:
				stick_finger = -1
				_stick()
			if ev.index == kamera_finger:
				kamera_finger = -1
		get_viewport().set_input_as_handled()
	elif ev is InputEventScreenDrag:
		if ev.index == stick_finger:
			stick_pos = ev.position
			var d := stick_pos - stick_mitte
			if d.length() > STICK_R * 1.6:
				stick_mitte = stick_pos - d.normalized() * STICK_R * 1.6
			_stick()
		elif ev.index == kamera_finger:
			spielerin.kamera_yaw -= ev.relative.x * DREH
			spielerin.kamera_pitch = clampf(spielerin.kamera_pitch - ev.relative.y * DREH, -1.2, 0.9)
		get_viewport().set_input_as_handled()

func _malen() -> void:
	var weiss := Color(1, 1, 1, 0.55)
	if stick_finger >= 0:
		flaeche.draw_circle(stick_mitte, STICK_R, Color(1, 1, 1, 0.10))
		flaeche.draw_arc(stick_mitte, STICK_R, 0, TAU, 48, weiss, 3.0, true)
		var p := stick_mitte + (stick_pos - stick_mitte).limit_length(STICK_R)
		flaeche.draw_circle(p, 46, Color(1, 1, 1, 0.45))
	else:
		var b := get_viewport().get_visible_rect().size
		var m := Vector2(230, b.y - 220)
		flaeche.draw_arc(m, STICK_R, 0, TAU, 48, Color(1, 1, 1, 0.22), 3.0, true)
		flaeche.draw_circle(m, 46, Color(1, 1, 1, 0.16))
	var k := _knoepfe()
	for n in k:
		var an := knopf_finger.values().has(n)
		var m: Vector2 = k[n][0]
		var r: float = k[n][1]
		flaeche.draw_circle(m, r, Color(0.05, 0.05, 0.08, 0.55 if an else 0.32))
		var rand := Color(1, 0.88, 0.55, 0.95) if an else Color(0.85, 0.70, 0.35, 0.8)
		flaeche.draw_arc(m, r, 0, TAU, 48, rand, 3.0, true)
		_symbol(n, m, r * 0.52, Color(1, 1, 1, 0.92))
		if n != "pause":
			var t: String = k[n][2]
			var g := 17
			var w := schrift.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, g).x
			flaeche.draw_string_outline(schrift, m + Vector2(-w * 0.5, r + 20), t, HORIZONTAL_ALIGNMENT_LEFT, -1, g, 5, Color(0, 0, 0, 0.7))
			flaeche.draw_string(schrift, m + Vector2(-w * 0.5, r + 20), t, HORIZONTAL_ALIGNMENT_LEFT, -1, g, Color(1, 1, 1, 0.9))

## Kleine Bilder in den Knoepfen (gezeichnet, keine Dateien)
func _symbol(n: String, m: Vector2, s: float, f: Color) -> void:
	match n:
		"hieb": # Schwert schraeg
			var d := Vector2(0.7, -0.7)
			var q := Vector2(0.7, 0.7)
			flaeche.draw_colored_polygon(PackedVector2Array([m - d * s * 0.35 + q * s * 0.09, m + d * s * 0.95, m - d * s * 0.35 - q * s * 0.09]), f)
			flaeche.draw_line(m - d * s * 0.35 + q * s * 0.32, m - d * s * 0.35 - q * s * 0.32, f, s * 0.12)
			flaeche.draw_line(m - d * s * 0.35, m - d * s * 0.8, f, s * 0.13)
			flaeche.draw_circle(m - d * s * 0.86, s * 0.1, f)
		"sprung": # Pfeil nach oben mit Fluegeln
			flaeche.draw_colored_polygon(PackedVector2Array([m + Vector2(0, -s), m + Vector2(s * 0.55, -s * 0.3), m + Vector2(s * 0.2, -s * 0.3), m + Vector2(s * 0.2, s * 0.8), m + Vector2(-s * 0.2, s * 0.8), m + Vector2(-s * 0.2, -s * 0.3), m + Vector2(-s * 0.55, -s * 0.3)]), f)
		"block": # Schild
			var pts := PackedVector2Array()
			pts.append(m + Vector2(-s * 0.75, -s * 0.8))
			pts.append(m + Vector2(s * 0.75, -s * 0.8))
			for i in 9:
				var t := float(i) / 8.0
				pts.append(m + Vector2(s * 0.75 * (1.0 - t), -s * 0.2 + s * 1.2 * sin(t * PI * 0.5)))
			for i in range(1, 9):
				var t := float(8 - i) / 8.0
				pts.append(m + Vector2(-s * 0.75 * (1.0 - t), -s * 0.2 + s * 1.2 * sin(t * PI * 0.5)))
			flaeche.draw_colored_polygon(pts, f)
			flaeche.draw_line(m + Vector2(0, -s * 0.55), m + Vector2(0, s * 0.6), Color(0.85, 0.65, 0.25), s * 0.14)
			flaeche.draw_line(m + Vector2(-s * 0.42, -s * 0.15), m + Vector2(s * 0.42, -s * 0.15), Color(0.85, 0.65, 0.25), s * 0.14)
		"spezial": # Wirbel
			var alt := m
			for i in 40:
				var t := float(i) / 39.0
				var p := m + Vector2(cos(t * TAU * 1.6), sin(t * TAU * 1.6)) * s * (0.1 + 0.9 * t)
				if i > 0: flaeche.draw_line(alt, p, f, s * 0.14, true)
				alt = p
		"ult": # Stern
			var pts := PackedVector2Array()
			for i in 10:
				var w := -PI * 0.5 + i * PI / 5.0
				pts.append(m + Vector2(cos(w), sin(w)) * s * (1.0 if i % 2 == 0 else 0.42))
			flaeche.draw_colored_polygon(pts, Color(1.0, 0.85, 0.4, 0.95))
		"pause":
			flaeche.draw_rect(Rect2(m + Vector2(-s * 0.55, -s * 0.6), Vector2(s * 0.35, s * 1.2)), f)
			flaeche.draw_rect(Rect2(m + Vector2(s * 0.2, -s * 0.6), Vector2(s * 0.35, s * 1.2)), f)
