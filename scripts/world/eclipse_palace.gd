class_name EclipsePalace
extends Skylands
## The Eclipse Palace: polished black stone, brass and coloured glass in the rain under a stopped sun. Built by tools/world/layout_palace.py and kit_palace.py.
## Shares the floating-isle ground of the Skylands.

const PALACE_ID := "eclipse_palace"
const ECLIPSE := Vector3(0, 0.36, -0.93)
const ROOMS := [["Gate of the Eclipse", 104.0], ["Ink Garden", -20.0], ["Clock Hall", -126.0]]
var _swings: Array = []

func map_name() -> String: return "The Eclipse Palace"

func _setup() -> void:
	data_dir = DIR + "eclipse_palace/"; kind = 2.0; void_y = 18.0; time_of_day = 22.0; _focus = Vector3(0, 40, 164)
	auto_weather = false; set_weather.call_deferred("rain", 0.0)

func zone_at(p: Vector3) -> String:
	if p.z > 104.0: return "palace_gate"
	if p.z > -20.0: return "ink_garden"
	if p.z > -126.0: return "clock_hall"
	return "throne"

func area_at(p: Vector3) -> String:
	for r in ROOMS: if p.z > r[1]: return r[0]
	return "Throne of Mnemon"

func _forecast() -> Array: return ["rain"]

func _probe_list() -> Array: return [[Vector3(0, 53, -74), Vector3(46, 24, 90), true, Color("3a3350"), 0.5], [Vector3(0, 63, -190), Vector3(76, 30, 76), false], [Vector3(0, 47, 146), Vector3(64, 26, 60), false], [Vector3(0, 48, 46), Vector3(110, 26, 110), false]]

func _make_ground() -> void:
	super()
	var t: ShaderMaterial = _mats["Terrain"]; t.set_shader_parameter("slab_m", 6.0); t.set_shader_parameter("slab_tint", Vector3(0.036, 0.034, 0.041)); t.set_shader_parameter("slab_metal", 1.0); t.set_shader_parameter("hero_all", 1.0)
	for w: ShaderMaterial in _waters: w.set_shader_parameter("absorb", Vector3(2.6, 2.8, 2.0)); w.set_shader_parameter("scatter", Color("0c0a14")); w.set_shader_parameter("deep", Color("05040a"))   # everything wet in here is ink
	for c in get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).material_override is ShaderMaterial and ((c as MeshInstance3D).material_override as ShaderMaterial).shader.resource_path.ends_with("world_fall.gdshader"):
			var m: ShaderMaterial = (c as MeshInstance3D).material_override; m.set_shader_parameter("body", Color("14101f")); m.set_shader_parameter("crest", Color("5a4a86"))

func _place_special(parent: Node3D, kit: String, list: Array) -> bool:
	if kit == "gear":
		for i in list.size(): _place_spinner(parent, kit, list[i], Vector3.ZERO, (0.008 if i % 2 else -0.011) / float(list[i][4]))
		return true
	if kit == "pendulum":
		for e in list:
			var n := Node3D.new(); n.transform = _xf(e); parent.add_child(n); _swings.append([n, float(e[2])])
			for m in _mesh_of(kit):
				var mi := MeshInstance3D.new(); mi.mesh = m[1]; n.add_child(mi)
		return true
	return false

func _process(dt: float) -> void:
	super(dt)
	for s in _swings: (s[0] as Node3D).rotation.z = 0.42 * sin(_t * 0.8 + s[1])

func _zone_weights(p: Vector3) -> Vector3: return Vector3(0, smoothstep(-126.0, -146.0, p.z), smoothstep(-20.0, -40.0, p.z) * smoothstep(-128.0, -112.0, p.z))   # y throne, z hall

func _tune(m: Dictionary) -> void:   # the hour never changes in here
	var throne := _w.y
	m.skies = {storm = 0.62, night = 0.38}; m.sky_energy = 1.5; m.tint = Vector3(0.62, 0.46, 1.12).lerp(Vector3(0.95, 0.42, 0.95), throne * 0.6); m.night = 0.75; m.stars = 0.35; m.moon = 0.0; m.eclipse = 1.0; m.aurora = 0.0
	m.sun_dir = ECLIPSE.normalized(); m.light_dir = Vector3(-0.35, 0.72, -0.60).normalized(); m.moon_dir = m.sun_dir; m.sun = Color("a99cf0"); m.sun_energy = 0.75
	m.fog = Color("2a2144").lerp(Color("3a1c3c"), throne * 0.6); m.haze = Color("4a3478").lerp(Color("5c2a5c"), throne * 0.6); m.bounce = Color("4a4270"); m.bounce_energy = 0.55; m.haze_amount = 0.8; m.fog_begin = 18.0; m.fog_end = 330.0; m.fog_max = 0.92; m.vol = 0.010; m.shafts = 0.05; m.glow = 0.55; m.exposure = 1.45; m.contrast = 1.08; m.sat = 1.05
	_sea_mat.set_shader_parameter("horizon", m.haze); _sea_mat.set_shader_parameter("light_dir", m.light_dir); _sea_mat.set_shader_parameter("light_col", Color("4c3f78")); _sea_mat.set_shader_parameter("shade_col", Color("171226")); _sea_mat.set_shader_parameter("power", 0.7)

func _lamp_power() -> float: return 1.0

func _meadow() -> Dictionary: return {"grass_g": Color("2c3334"), "grass_d": Color("47424c"), "rock_a": Color("3c3a42"), "rock_b": Color("29282e"), "ring_col": Color("8a6a38"), "ring_glow": Color("6a4ae0"), "ring_power": 1.2, "lush": 0.9}

func _leaf_tones() -> Dictionary: return {"cypress": ["cypress", 0.018, 0.0, "808a90", "606a78", 0.7], "ivy": ["broad", 0.02, 0.0, "78888c", "606878", 0.6], "lavender": ["lavender", 0.13, 0.0, "c0b8ff", "a898ff", 1.2]}

func _make_particles() -> void:
	super()
	_fx["embers"] = _particles(70, 10.0, Vector3(22, 8, 22), Vector3(0.3, 0.5, 0.2), 0.6, 0.016, [Color(1.8, 1.1, 0.5), Color(1.0, 0.7, 1.9)], 1.4, 0.0, 2.2)

func _fx_state(_m: Dictionary, _lamp: float) -> void: _emit("fireflies", false); _emit("leaves", false)
