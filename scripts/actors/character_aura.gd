class_name CharacterAura
extends Node3D
## Soft particle auras for cosmetics. make(id) knows the ids below; anything else becomes a gentle sparkle in a colour derived from the id.

const KINDS := {
	"aura_petals": {"colors": ["ffc2d8", "ff8fb8"], "shape": "leaf", "n": 14, "life": 3.2, "size": 0.075, "up": -0.15, "spin": 1.0},
	"aura_flame": {"colors": ["fff0a0", "ff8a2a", "e8301c"], "shape": "flame", "n": 26, "life": 0.9, "size": 0.20, "up": 1.5, "spin": 0.2},
	"aura_stars": {"colors": ["fff6c0", "ffd84a"], "shape": "star", "n": 14, "life": 2.0, "size": 0.12, "up": 0.35, "spin": 0.6},
	"aura_frost": {"colors": ["ffffff", "9fe4ff"], "shape": "star", "n": 18, "life": 2.4, "size": 0.09, "up": -0.12, "spin": 0.4},
	"aura_shadow": {"colors": ["7a3cff", "2a1050"], "shape": "flame", "n": 22, "life": 1.4, "size": 0.24, "up": 0.7, "spin": 0.3},
	"aura_notes": {"colors": ["7af0ff", "ff7ae0"], "shape": "note", "n": 9, "life": 2.2, "size": 0.15, "up": 0.5, "spin": 0.4},
	"aura_bubbles": {"colors": ["c8f8ff", "a0d8ff"], "shape": "ring", "n": 12, "life": 2.6, "size": 0.12, "up": 0.45, "spin": 0.3},
	"aura_storm": {"colors": ["ffffff", "8ab8ff"], "shape": "bolt", "n": 8, "life": 0.35, "size": 0.32, "up": 0.0, "spin": 0.0},
}
static var _tex := {}

static func make(id: String) -> CharacterAura:
	var k := id if KINDS.has(id) else ("aura_" + id if KINDS.has("aura_" + id) else "")
	var d: Dictionary = KINDS[k] if k != "" else {"colors": [Color.from_hsv(fposmod(absf(float(id.hash())) * 0.000137, 1.0), 0.45, 1.0).to_html(false), "ffffff"], "shape": "star", "n": 12, "life": 2.0, "size": 0.10, "up": 0.3, "spin": 0.5}
	var a := CharacterAura.new()
	a._build(d)
	return a

func _build(d: Dictionary) -> void:
	var p := CPUParticles3D.new()
	p.amount = d["n"]; p.lifetime = d["life"]; p.preprocess = d["life"]; p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
	p.emission_ring_axis = Vector3.UP; p.emission_ring_radius = 0.62; p.emission_ring_inner_radius = 0.34; p.emission_ring_height = 1.3
	p.position.y = 0.85 if d["up"] < 1.0 else 0.6
	p.direction = Vector3.UP; p.spread = 25.0; p.gravity = Vector3.ZERO
	p.initial_velocity_min = d["up"] * 0.6; p.initial_velocity_max = d["up"] * 1.2
	p.angle_max = 180.0 * d["spin"]; p.angular_velocity_min = -90.0 * d["spin"]; p.angular_velocity_max = 90.0 * d["spin"]
	p.orbit_velocity_min = 0.0; p.orbit_velocity_max = 0.0
	p.scale_amount_min = 0.6; p.scale_amount_max = 1.2
	var c := Curve.new(); c.add_point(Vector2(0, 0)); c.add_point(Vector2(0.2, 1)); c.add_point(Vector2(0.7, 0.9)); c.add_point(Vector2(1, 0)); p.scale_amount_curve = c
	var g := Gradient.new(); var cs: Array = d["colors"]
	g.set_color(0, Color(cs[0])); g.set_color(1, Color(cs[-1]))
	if cs.size() > 2: g.add_point(0.45, Color(cs[1]))
	p.color_ramp = g
	var q := QuadMesh.new(); q.size = Vector2.ONE * float(d["size"])
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.albedo_texture = _shape(d["shape"]); m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.disable_receive_shadows = true
	q.material = m; p.mesh = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)

static func _shape(s: String) -> ImageTexture:
	if _tex.has(s): return _tex[s]
	var n := 64; var im := Image.create(n, n, true, Image.FORMAT_RGBA8)
	for y in n:
		for x in n:
			var p := Vector2((x + 0.5) / n * 2.0 - 1.0, 1.0 - (y + 0.5) / n * 2.0); var d := 1.0
			match s:
				"star": d = pow(absf(p.x), 0.55) + pow(absf(p.y), 0.55) - 0.95
				"leaf": d = absf(p.x) - 0.42 * sqrt(maxf(0.0, 1.0 - p.y * p.y)) * (0.75 + 0.35 * p.y)
				"flame": var yy := (p.y + 1.0) * 0.5; d = absf(p.x + 0.16 * sin(yy * 5.0) * yy) - 0.55 * pow(maxf(0.0, 1.0 - yy), 0.8) * smoothstep(0.0, 0.22, yy)
				"ring": var r := p.length(); d = absf(r - 0.78) - 0.10; d = minf(d, (p - Vector2(-0.3, 0.35)).length() - 0.14)
				"note": d = minf(((p - Vector2(-0.18, -0.55)) * Vector2(0.8, 1.1)).length() - 0.28, maxf(absf(p.x - 0.12) - 0.06, absf(p.y - 0.12) - 0.70)); d = minf(d, maxf(absf(p.y - 0.62 + (p.x - 0.12) * 0.7) - 0.14, absf(p.x - 0.34) - 0.24))
				"bolt": d = minf(maxf(absf(p.x - p.y * 0.35 - 0.12) - 0.10 * (1.2 - p.y), absf(p.y - 0.45) - 0.5), maxf(absf(p.x - p.y * 0.35 + 0.12) - 0.10 * (1.0 + p.y), absf(p.y + 0.45) - 0.5))
			im.set_pixel(x, y, Color(1, 1, 1, clampf(0.5 - d * 14.0, 0.0, 1.0)))
	im.generate_mipmaps()
	_tex[s] = ImageTexture.create_from_image(im)
	return _tex[s]
