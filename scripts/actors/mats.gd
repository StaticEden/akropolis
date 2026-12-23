class_name Mats
## Physically based materials for people, gear, creatures and items. glTF materials carry only a name: "Slot.surface" (Primary.leather, Metal.steel, Trim.brass, Glow.gem ...).
## The slot decides who picks the colour (Primary/Secondary are dyed, Metal/Trim/Fixed keep their own), the surface decides the scanned texture. Shared through a cache.

const PBR := preload("res://shaders/char_pbr.gdshader")
const DIR := "res://assets/textures/pbr/"
## uv = repeats per UV unit (UVs are metres), base = colour when the slot is not dyed
const SURF := {
	"leather": {"uv": 3.2, "bump": 1.0, "rough": 0.95, "wear": Color(0.42, 0.33, 0.26), "base": Color(0.10, 0.075, 0.06)},
	"hide": {"uv": 4.0, "bump": 1.0, "rough": 1.0, "wear": Color(0.40, 0.36, 0.33), "base": Color(0.045, 0.043, 0.045)},
	"suede": {"uv": 4.0, "bump": 1.0, "rough": 1.6, "wear": Color(0.45, 0.38, 0.32), "sheen": 0.25, "base": Color(0.16, 0.11, 0.08)},
	"quilt": {"uv": 3.0, "bump": 1.0, "rough": 1.2, "wear": Color(0.4, 0.33, 0.28), "base": Color(0.07, 0.05, 0.05)},
	"scale": {"uv": 4.0, "bump": 1.2, "rough": 1.3, "wear": Color(0.5, 0.48, 0.42), "base": Color(0.09, 0.09, 0.085)},
	"linen": {"uv": 5.0, "bump": 1.0, "rough": 1.7, "wear": Color(0.6, 0.57, 0.5), "sheen": 0.15, "base": Color(0.55, 0.51, 0.44)},
	"cloth": {"uv": 7.0, "bump": 0.9, "rough": 1.2, "wear": Color(0.5, 0.48, 0.44), "sheen": 0.2, "base": Color(0.10, 0.10, 0.115)},
	"wool": {"uv": 6.0, "bump": 1.2, "rough": 1.1, "wear": Color(0.45, 0.42, 0.38), "sheen": 0.3, "base": Color(0.14, 0.13, 0.13)},
	"silk": {"uv": 6.0, "bump": 0.8, "rough": 0.42, "wear": Color(0.6, 0.57, 0.5), "sheen": 0.45, "base": Color(0.30, 0.05, 0.06)},
	"cord": {"uv": 5.0, "bump": 1.0, "rough": 1.1, "wear": Color(0.45, 0.42, 0.38), "sheen": 0.3, "base": Color(0.12, 0.10, 0.09)},
	"felt": {"uv": 5.0, "bump": 1.4, "rough": 1.2, "wear": Color(0.45, 0.42, 0.38), "sheen": 0.4, "base": Color(0.12, 0.115, 0.11)},
	"fur": {"uv": 6.0, "bump": 1.6, "rough": 1.2, "wear": Color(0.6, 0.55, 0.5), "sheen": 0.5, "base": Color(0.20, 0.16, 0.13)},
	"steel": {"uv": 2.0, "metal": 1.0, "bump": 0.8, "rough": 1.15, "radd": 0.06, "wear": Color(0.86, 0.85, 0.83), "wm": 1.0, "base": Color(0.42, 0.42, 0.43)},
	"dark": {"uv": 2.0, "metal": 1.0, "bump": 0.9, "rough": 1.0, "radd": 0.10, "tex": "iron", "wear": Color(0.72, 0.71, 0.70), "wm": 1.0, "base": Color(0.085, 0.085, 0.095)},
	"silver": {"uv": 2.0, "metal": 1.0, "bump": 0.6, "rough": 0.9, "tex": "steel", "wear": Color(0.95, 0.94, 0.9), "wm": 1.0, "base": Color(0.70, 0.69, 0.67)},
	"brass": {"uv": 2.0, "metal": 1.0, "bump": 0.8, "rough": 1.6, "radd": 0.16, "wear": Color(0.98, 0.84, 0.52), "wm": 1.0, "base": Color(0.55, 0.38, 0.16)},
	"gold": {"uv": 2.0, "metal": 1.0, "bump": 0.8, "rough": 1.4, "radd": 0.10, "tex": "brass", "wear": Color(1.0, 0.88, 0.58), "wm": 1.0, "base": Color(0.80, 0.56, 0.22)},
	"bronze": {"uv": 2.0, "metal": 1.0, "bump": 0.9, "rough": 1.1, "radd": 0.12, "tex": "steel", "wear": Color(0.95, 0.70, 0.45), "wm": 1.0, "base": Color(0.42, 0.24, 0.12)},
	"chain": {"uv": 7.0, "metal": 1.0, "bump": 1.6, "rough": 1.1, "wear": Color(0.8, 0.8, 0.8), "wm": 1.0, "base": Color(0.42, 0.42, 0.44)},
	"wood": {"uv": 1.6, "bump": 1.0, "rough": 1.0, "wear": Color(0.45, 0.34, 0.24), "base": Color(0.16, 0.10, 0.065)},
	"bone": {"uv": 2.0, "bump": 0.5, "rough": 1.0, "tex": "hide", "wear": Color(0.9, 0.85, 0.75), "base": Color(0.66, 0.60, 0.49)},
	"stone": {"uv": 1.2, "bump": 1.4, "rough": 1.5, "tex": "suede", "wear": Color(0.75, 0.73, 0.70), "base": Color(0.42, 0.41, 0.39)},
	"leaf": {"uv": 9.0, "bump": 0.8, "rough": 1.3, "tex": "hide", "wear": Color(0.20, 0.22, 0.10), "base": Color(0.055, 0.075, 0.035)},
	"membrane": {"uv": 2.4, "bump": 0.8, "rough": 0.8, "tex": "scale", "wear": Color(1, 1, 1), "base": Color(0.05, 0.03, 0.08), "energy": 0.9},
	"marble": {"uv": 0.8, "bump": 0.5, "rough": 1.0, "radd": 0.30, "wear": Color(0.92, 0.90, 0.86), "base": Color(0.70, 0.68, 0.64)},
	"gem": {"uv": 1.0, "bump": 0.0, "rough": 0.0, "radd": 0.06, "tex": "", "wear": Color(1, 1, 1), "base": Color(0.05, 0.10, 0.30)},
}
const DEFAULT := {"Primary": "cloth", "Secondary": "leather", "Metal": "steel", "Trim": "brass", "Glow": "gem", "Cloth": "cloth", "Fur": "fur", "Horn": "bone", "Accent": "gem"}
static var _cache := {}

static func surface(m: ShaderMaterial, surf: String) -> void:
	var s: Dictionary = SURF.get(surf, SURF["cloth"]); var t: String = s.get("tex", surf if surf != "fur" else "felt")
	if t != "" and ResourceLoader.exists(DIR + t + "_col.jpg"):
		m.set_shader_parameter("col", load(DIR + t + "_col.jpg")); m.set_shader_parameter("nrm", load(DIR + t + "_nrm.jpg")); m.set_shader_parameter("orm", load(DIR + t + "_orm.jpg")); m.set_shader_parameter("gain", 4.673)
	m.set_shader_parameter("uv_scale", s["uv"]); m.set_shader_parameter("rough_mul", s["rough"]); m.set_shader_parameter("rough_add", s.get("radd", 0.0)); m.set_shader_parameter("metal", s.get("metal", 0.0))
	m.set_shader_parameter("bump", s["bump"]); m.set_shader_parameter("wear_color", s["wear"]); m.set_shader_parameter("wear_metal", s.get("wm", 0.0)); m.set_shader_parameter("sheen", s.get("sheen", 0.0))

## key = slot, tone = the colour for it, glow = emission (black = none)
static func material(src: Material, key: String, tone: Color, glow := Color.BLACK) -> Material:
	var nm := src.resource_name if src else key
	var surf := nm.get_slice(".", 1) if nm.contains(".") and SURF.has(nm.get_slice(".", 1)) else ""
	var k := "%s|%s|%s|%s" % [str(src.get_instance_id()) if src is BaseMaterial3D and src.albedo_texture else nm, key, tone.to_html(), glow.to_html()]
	if _cache.has(k): return _cache[k]
	var m := ShaderMaterial.new(); m.shader = PBR; m.resource_name = nm
	var tex: Texture2D = src.albedo_texture if src is BaseMaterial3D else null
	if surf != "":
		surface(m, surf); m.set_shader_parameter("vc", 1.0); m.set_shader_parameter("tint", tone)
	elif tex:
		m.set_shader_parameter("col", tex); m.set_shader_parameter("tint", tone); m.set_shader_parameter("metal", src.metallic); m.set_shader_parameter("rough_mul", src.roughness)
		if src.normal_texture: m.set_shader_parameter("nrm", src.normal_texture)
		if src.roughness_texture: m.set_shader_parameter("orm", src.roughness_texture)
	else:
		surface(m, DEFAULT.get(key, "leather")); m.set_shader_parameter("tint", tone)
		if src is BaseMaterial3D and src.metallic > 0.5: surface(m, "steel")
	var g := glow
	if g == Color.BLACK and src is BaseMaterial3D and src.emission_enabled: g = src.emission
	if g != Color.BLACK: m.set_shader_parameter("glow", g); m.set_shader_parameter("glow_energy", SURF.get(surf, {}).get("energy", 2.2))
	_cache[k] = m
	return m

## feathers, fur, membranes: cut-out cards with their own texture
const CARD := preload("res://shaders/char_card.gdshader")
static func card(src: BaseMaterial3D) -> Material:
	var k := "card%d" % src.get_instance_id()
	if _cache.has(k): return _cache[k]
	var m := ShaderMaterial.new(); m.shader = CARD; m.resource_name = src.resource_name
	for p in [["col", src.albedo_texture], ["nrm", src.normal_texture], ["emi", src.emission_texture]]: if p[1]: m.set_shader_parameter(p[0], p[1])
	m.set_shader_parameter("tint", src.albedo_color); m.set_shader_parameter("rough", src.roughness); m.set_shader_parameter("metal", src.metallic); m.set_shader_parameter("cut", src.alpha_scissor_threshold)
	if src.emission_enabled: m.set_shader_parameter("glow", src.emission); m.set_shader_parameter("glow_energy", src.emission_energy_multiplier * 1.6)
	_cache[k] = m
	return m

static func own_color(src: Material, slot: String) -> Color:
	var nm := src.resource_name; var surf := nm.get_slice(".", 1) if nm.contains(".") else ""
	if SURF.has(surf): return SURF[surf]["base"]
	return src.albedo_color if src is BaseMaterial3D else Color(0.5, 0.5, 0.5)

## Whole models with their own materials: creatures, weapons, props.
static func apply(n: Node, colors := {}) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(i)
			if m is BaseMaterial3D and m.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR: n.set_surface_override_material(i, card(m)); continue
			if m is BaseMaterial3D and m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
				var slot := m.resource_name.get_slice(".", 0); var c: Color = colors.get(slot, own_color(m, slot))
				n.set_surface_override_material(i, material(m, slot, c, (c if colors.has(slot) else m.albedo_color) if slot == "Glow" else Color.BLACK))
	for c in n.get_children(): apply(c, colors)
