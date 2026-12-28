extends Node3D
## Herz zum Einsammeln: gibt ein Leben zurueck und waechst nach einer Weile nach.

const NACHWACHSEN := 60.0
var spielerin: Node3D
var bereit := true
var warten := 0.0
var bild: MeshInstance3D
var licht: OmniLight3D

static func herz_netz() -> ArrayMesh:
	# Gewoelbte Herzform aus Ringen, vorne und hinten gleich
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var N := 40
	var R := 9
	for seite in [1.0, -1.0]:
		for r in R:
			for i in N:
				var e: Array = []
				for q in [[r, i], [r + 1, i], [r + 1, i + 1], [r, i + 1]]:
					var s: float = sin(float(q[0]) / R * PI * 0.5)
					var t := TAU * float(q[1]) / N
					var x := 16.0 * pow(sin(t), 3.0)
					var y := 13.0 * cos(t) - 5.0 * cos(2.0 * t) - 2.0 * cos(3.0 * t) - cos(4.0 * t)
					e.append(Vector3(x * s, y * s + 1.5 * (1.0 - s), seite * 6.0 * sqrt(maxf(0.0, 1.0 - s * s))) / 80.0)
				var f := [0, 1, 2, 0, 2, 3] if seite < 0.0 else [0, 2, 1, 0, 3, 2]
				for k in f:
					st.set_smooth_group(0)
					st.add_vertex(e[k])
	st.index()
	st.generate_normals()
	return st.commit()

func _ready() -> void:
	bild = MeshInstance3D.new()
	bild.mesh = herz_netz()
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.9, 0.05, 0.10)
	m.roughness = 0.22
	m.emission_enabled = true
	m.emission = Color(0.9, 0.04, 0.10)
	m.emission_energy_multiplier = 0.7
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	bild.material_override = m
	bild.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(bild)
	licht = OmniLight3D.new()
	licht.light_color = Color(1.0, 0.25, 0.3)
	licht.light_energy = 0.5
	licht.omni_range = 2.2
	licht.position.y = 1.0
	add_child(licht)

func _process(delta: float) -> void:
	if not bereit:
		warten -= delta
		if warten <= 0.0:
			neu()
		return
	var t := Time.get_ticks_msec() * 0.001
	bild.position.y = 0.95 + 0.08 * sin(t * 2.0)
	bild.rotation.y = t * 1.3
	bild.scale = Vector3.ONE * (1.25 + 0.10 * pow(maxf(0.0, sin(t * 5.0)), 6.0))
	var d := spielerin.global_position - global_position
	if Vector2(d.x, d.z).length() < 0.95 and absf(d.y) < 1.4 and spielerin.heilen():
		bereit = false
		warten = NACHWACHSEN
		bild.visible = false
		licht.visible = false
		preload("res://effekte.gd").stoss(get_parent(), global_position + Vector3.UP, Color(1.0, 0.2, 0.3), 22, 2.6, 0.06)

func neu() -> void:
	bereit = true
	bild.visible = true
	licht.visible = true
