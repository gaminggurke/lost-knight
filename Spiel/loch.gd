extends Node3D
## Schwarzes Loch in einer Wand. +Z zeigt aus der Wand heraus.

const TON := preload("res://ton.gd")
const DAUER := 0.7
var mat: ShaderMaterial
var licht: OmniLight3D
var rauch: CPUParticles3D

func _ready() -> void:
	var q := QuadMesh.new()
	q.size = Vector2(3.4, 3.4)
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform float offen = 0.0;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
	return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
void fragment() {
	vec2 p = (UV - 0.5) * 3.4;
	float r = length(p);
	float a = atan(p.y, p.x);
	// Strudel: innen dreht es sich staerker als aussen
	float w = a + 2.2 / (r + 0.35) - TIME * 1.4;
	vec2 k = vec2(cos(w), sin(w)) * r;
	float f = n(k * 3.0 + 7.0) * 0.6 + n(k * 7.0 - TIME) * 0.4;
	float R = offen * (1.12 + 0.16 * f);
	float kern = 1.0 - smoothstep(R - 0.10, R, r);
	float rand = exp(-pow((r - R) / 0.10, 2.0)) * offen;
	float adern = smoothstep(0.25, 1.3, r) * pow(f, 3.0) * 0.5;
	vec3 lila = vec3(0.42, 0.10, 0.95);
	ALBEDO = lila * (rand * 1.7 * (0.5 + f) + adern * kern);
	float ranken = (1.0 - smoothstep(R, R + 0.42 * f + 0.05, r)) * smoothstep(0.45, 0.75, f) * offen;
	ALPHA = clamp(max(max(kern, rand * 0.8), ranken * 0.85), 0.0, 1.0);
}"""
	mat = ShaderMaterial.new()
	mat.shader = sh
	var m := MeshInstance3D.new()
	m.mesh = q
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	licht = OmniLight3D.new()
	licht.light_color = Color(0.5, 0.2, 1.0)
	licht.light_energy = 0.0
	licht.omni_range = 4.5
	licht.position.z = 0.7
	add_child(licht)
	rauch = CPUParticles3D.new()
	rauch.amount = 26
	rauch.lifetime = 1.3
	rauch.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	rauch.emission_ring_axis = Vector3.BACK
	rauch.emission_ring_radius = 1.1
	rauch.emission_ring_inner_radius = 0.8
	rauch.emission_ring_height = 0.05
	rauch.direction = Vector3.BACK
	rauch.spread = 40.0
	rauch.gravity = Vector3(0, 0.5, 0)
	rauch.initial_velocity_min = 0.2
	rauch.initial_velocity_max = 0.8
	var c := Curve.new()
	c.add_point(Vector2(0, 0.2)); c.add_point(Vector2(0.3, 1)); c.add_point(Vector2(1, 0))
	rauch.scale_amount_curve = c
	var km := SphereMesh.new()
	km.radius = 0.05; km.height = 0.1; km.radial_segments = 6; km.rings = 3
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = Color(0.03, 0.01, 0.06)
	km.material = sm
	rauch.mesh = km
	add_child(rauch)
	var t := create_tween()
	t.tween_method(_offen, 0.0, 1.0, DAUER).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _offen(v: float) -> void:
	mat.set_shader_parameter("offen", maxf(v, 0.0))
	licht.light_energy = 3.0 * maxf(v, 0.0)

func schliessen() -> void:
	rauch.emitting = false
	TON.ort("portal_zu", global_position, -7.0)
	var t := create_tween()
	t.tween_method(_offen, 1.0, 0.0, 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	t.tween_interval(1.0)
	t.tween_callback(queue_free)
