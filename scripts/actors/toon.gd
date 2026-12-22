class_name Toon
## Turns imported glTF materials into anime materials (flat bands plus an ink outline). Shared through a cache.

const CHAR := preload("res://shaders/toon_char.gdshader")
const LINE := preload("res://shaders/toon_outline.gdshader")
static var _cache := {}
static var _lines := {}

static func outline(c: Color, width := 1.0) -> ShaderMaterial:
	var k := "%s|%.1f" % [c.to_html(false), width]
	if not _lines.has(k):
		var m := ShaderMaterial.new()
		m.shader = LINE
		var ink := Color.from_hsv(c.h, minf(c.s * 1.1 + 0.1, 0.75), c.v * 0.28)
		m.set_shader_parameter("line", ink)
		m.set_shader_parameter("width", width)
		_lines[k] = m
	return _lines[k]

static func material(src: BaseMaterial3D, key: String, tone: Color, glow := Color.BLACK) -> Material:
	var k := "%d|%s|%s|%s" % [src.get_instance_id(), key, tone.to_html(), glow.to_html()]
	if _cache.has(k): return _cache[k]
	var m := ShaderMaterial.new()
	m.shader = CHAR
	m.set_shader_parameter("tint", tone)
	if src.albedo_texture: m.set_shader_parameter("tex", src.albedo_texture)
	m.set_shader_parameter("detail", {"Skin": 0.15, "Hair": 0.25, "Metal": 0.2}.get(key, 0.4))
	m.set_shader_parameter("metal", 1.0 if key in ["Metal", "Trim"] or src.metallic > 0.5 else 0.0)
	m.set_shader_parameter("hair", 1.0 if key == "Hair" else 0.0)
	m.set_shader_parameter("skin", 1.0 if key == "Skin" else 0.0)
	var g := glow
	if g == Color.BLACK and src.emission_enabled: g = src.emission
	if g != Color.BLACK:
		m.set_shader_parameter("glow", g)
		m.set_shader_parameter("glow_energy", 1.5)
	if not key in ["Eyes", "Pupil", "EyeWhite", "Lash", "Glow", "Face"]: m.next_pass = outline(tone)
	_cache[k] = m
	return m

## For static or animated models with their own materials: monsters, weapons, props.
static func toonify(n: Node, width := 1.0) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(i)
			if m is BaseMaterial3D and m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
				n.set_surface_override_material(i, material(m, m.resource_name.get_slice(".", 0), m.albedo_color))
	for c in n.get_children(): toonify(c, width)
