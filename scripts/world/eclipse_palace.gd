class_name EclipsePalace
extends Skylands
## The Eclipse Palace: black and white marble under a stopped sun-clock. Built by tools/world/layout_palace.py and kit_palace.py.
## Shares the floating-isle ground of the Skylands.

const PALACE_ID := "eclipse_palace"
const ECLIPSE := Vector3(0, 0.40, -0.9165)
var _clock: Node3D
var _swings: Array = []

func map_name() -> String: return "The Eclipse Palace"

func _setup() -> void:
	data_dir = DIR + "eclipse_palace/"; kind = 2.0; void_y = 18.0; time_of_day = 12.0; _focus = Vector3(0, 40, 164)

func zone_at(p: Vector3) -> String:
	if p.z > 104.0: return "palace_gate"
	if p.z > -20.0: return "ink_garden"
	if p.z > -126.0: return "clock_hall"
	return "throne"

func _make_ground() -> void:
	super()
	(_mats["Terrain"] as ShaderMaterial).set_shader_parameter("ring_a", Color("ffd27a")); (_mats["Terrain"] as ShaderMaterial).set_shader_parameter("ring_b", Color("ff7aa8")); (_mats["Terrain"] as ShaderMaterial).set_shader_parameter("ring_floor", Color("6a5a96"))
	for c in get_children():   # everything wet in here is ink
		if c is MeshInstance3D and (c as MeshInstance3D).material_override is ShaderMaterial:
			var m: ShaderMaterial = (c as MeshInstance3D).material_override
			if m.shader.resource_path.ends_with("world_water.gdshader"):
				m.set_shader_parameter("deep", Color("140a2e")); m.set_shader_parameter("mid", Color("2a1a58")); m.set_shader_parameter("shallow", Color("5a3f9c"))
			elif m.shader.resource_path.ends_with("world_fall.gdshader"):
				m.set_shader_parameter("body", Color("2c1a5c")); m.set_shader_parameter("dark", Color("140a30")); m.set_shader_parameter("pale", Color("6a4cb8")); m.set_shader_parameter("crest", Color("c49cff"))

func _place_special(parent: Node3D, kit: String, list: Array) -> bool:
	if kit == "gear":
		for i in list.size(): _place_spinner(parent, kit, list[i], Vector3.ZERO, (0.02 if i % 2 else -0.026) / float(list[i][4]))
		return true
	if kit == "pendulum":
		for e in list:
			var n := Node3D.new(); n.transform = _xf(e); parent.add_child(n); _swings.append([n, float(e[2])])
			for m in _mesh_of(kit):
				var mi := MeshInstance3D.new(); mi.mesh = m[1]; n.add_child(mi)
		return true
	return false

func _extra() -> void:
	_clock = Node3D.new(); _clock.name = "SunClock"; add_child(_clock)
	var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.vertex_color_use_as_albedo = true; sm.albedo_color = Color(1.12, 1.05, 1.0); sm.disable_fog = true; sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for m in _mesh_of("sun_clock"):
		var mi := MeshInstance3D.new(); mi.mesh = m[1]; mi.material_override = sm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 400.0; _clock.add_child(mi)
	_clock.scale = Vector3.ONE * 1.55; _clock.rotation.x = 0.40

func _process(dt: float) -> void:
	_base_process(dt)
	var cam := get_viewport().get_camera_3d(); var p := cam.global_position if cam else _focus
	_clock.position = p + ECLIPSE * 900.0
	for s in _swings: (s[0] as Node3D).rotation.z = 0.42 * sin(_t * 0.8 + s[1])

func _zone_weights(p: Vector3) -> Vector3: return Vector3(smoothstep(-20.0, -40.0, p.z) * smoothstep(-128.0, -112.0, p.z), smoothstep(-126.0, -146.0, p.z), 0)   # x hall, y throne

func _tune(m: Dictionary) -> void:
	for k in [["zenith", "120838"], ["middle", "4c2288"], ["horizon", "ff8f7a"], ["c_lit", "ffc49a"], ["c_mid", "b0609c"], ["c_deep", "472a7e"], ["sun", "e6dcff"], ["ambient", "7a68be"], ["sky_amb", "a98ae0"], ["fog", "9a5aa8"], ["water", "e8d8ff"]]: m[k[0]] = Color(k[1])
	m.horizon = (m.horizon as Color).lerp(Color("ff5f86"), _w.y * 0.6); m.ambient = (m.ambient as Color).lerp(Color("8a70c8"), _w.x)
	m.sun_dir = ECLIPSE.normalized(); m.light_dir = Vector3(-0.50, 0.78, 0.38).normalized(); m.moon_dir = Vector3(0, -1, 0.01).normalized(); m.night = 0.8; m.sun_energy = 0.92; m.eclipse = 1.0; m.ranges = 0.0; m.aurora = 0.0; m.fog_begin = 60.0; m.fog_end = 700.0; m.fog_max = 0.6; m.cloud_alpha = 0.95; m.water_glitter = 0.7; m.shafts = 0.10; m.glow = 0.7

func _lamp_power() -> float: return 0.95

func _meadow() -> Dictionary: return {"grass_a": Color("8c7cd8"), "grass_b": Color("a996ee"), "grass_c": Color("6656b4"), "grass_d": Color("dcb4ee")}

func _leaf_tones() -> Dictionary:
	return {"sakura": [0.05, "ffffff", "e2d8f6", "a892d8", "ffe8f4"], "broad": [0.04, "7d62c4", "4c388e", "2c1f60", "9a6cc8"], "cypress": [0.022, "6a55b0", "3d2d7c", "241a54", "7c60bc"], "olive": [0.05, "8f7ad0", "5c479c", "33246a", "a884d0"]}

func _make_particles() -> void:
	super()
	_fx["embers"] = _particles(120, 10.0, Vector3(22, 8, 22), Vector3(0.3, 0.5, 0.2), 0.6, 0.05, [Color(1.9, 1.3, 0.7), Color(1.7, 0.8, 1.2), Color(1.2, 1.0, 1.9)], 1.4)

func _fx_state(_m: Dictionary, _lamp: float) -> void:
	_emit("fireflies", false)
	if _fx["embers"].has_meta("pm"): (_fx["embers"].get_meta("pm") as ShaderMaterial).set_shader_parameter("bright", 1.0)
