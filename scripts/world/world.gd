class_name World
extends MapBase
## Akropolis: city on the cliff, southern groves with Kallisto Cove, northern pass and the arena. North is -Z.
## Terrain and placement come from tools/world/layout.py, markers are baked into scenes/world.tscn.

const MAP_ID := "akropolis"
const ZONES := ["akropolis", "southern_groves", "northern_pass", "kolossus_arena"]
## the names people use: [name, x, z, radius], the first that fits wins
const AREAS := [["Harbour Plaza", 0, 6, 29], ["Temple Terrace", 0, -46, 29], ["The Belvedere", 82, 6, 15], ["Lighthouse Rock", 121, 6, 14], ["South Gate", 0, 92, 14], ["North Gate", 0, -92, 14], ["Kallisto Cove", 158, 334, 38], ["Kallisto Cove", 132, 336, 24], ["Drover's Camp", 28, 208, 17], ["The Great Olive", -21, 146, 17], ["Trampled Meadow", -96, 143, 28], ["Sculptors' Yard", 94, 215, 15],
	["Old Theatre", -84, 352, 21], ["The Smiling Head", -18, 310, 16], ["Colossus Ruins", 2, 330, 18], ["Fallen Temple", -7, 397, 22], ["The Vineyards", -102, 220, 30], ["Lykos' Camp", -22, -150, 17], ["The Frozen Wave", 36, -250, 22], ["Hollow of Ice", -60, -279, 29], ["Arena of the Colossus", 0, -400, 34]]
const FALLBACK := {"akropolis": "Old Town", "southern_groves": "Southern Groves", "northern_pass": "Northern Pass", "kolossus_arena": "Arena of the Colossus"}

func map_name() -> String: return "Akropolis"

func zone_at(p: Vector3) -> String:
	if Vector2(p.x, p.z + 400.0).length() < 33.0: return "kolossus_arena"
	if p.z < -90.0: return "northern_pass"
	if p.z > 92.0: return "southern_groves"
	return "akropolis"

func area_at(p: Vector3) -> String:
	for a in AREAS:
		if Vector2(p.x - a[1], p.z - a[2]).length() < a[3]: return a[0]
	return FALLBACK[zone_at(p)]

func _forecast() -> Array:
	if _w.x > 0.5: return ["snow", "overcast", "clear", "snow", "fair"]
	if _w.z > 0.5: return ["fair", "fair", "clear", "overcast", "rain", "fog"]
	return ["fair", "fair", "clear", "fair", "clear", "overcast", "fair", "rain"]

func _probe_list() -> Array:
	return [[Vector3(0, 30, 8), Vector3(62, 22, 62), false], [Vector3(0, 38.5, -45), Vector3(16, 11, 25), true, Color("6b5a44"), 0.5], [Vector3(80, 28, 6), Vector3(24, 16, 34), false], [Vector3(156, 4, 334), Vector3(70, 26, 66), false], [Vector3(0, 70, -400), Vector3(70, 26, 70), false], [Vector3(28, 16, 208), Vector3(36, 16, 36), false]]

func _make_ground() -> void:
	_make_terrain()
	(_mats["Terrain"] as ShaderMaterial).set_shader_parameter("sea_level", 0.0); (_mats["Terrain"] as ShaderMaterial).set_shader_parameter("caustic", 1.0)
	_make_water()

func _make_water() -> void:
	var m := _shader("water"); m.set_shader_parameter("foam_w", 0.42); m.set_shader_parameter("scale", 0.055); _waters.append(m)
	# fine near the coast, coarse far out; the swell dies before it reaches the beach
	for d in [[Vector2(320, 1000), Vector3(255, 0, 0), 128, 320, 0.30], [Vector2(2200, 3000), Vector3(1515, -0.02, 0), 90, 120, 1.0]]:
		var pm := PlaneMesh.new(); pm.size = d[0]; pm.subdivide_width = d[2]; pm.subdivide_depth = d[3]; var sm := m if d[4] == 1.0 else m.duplicate() as ShaderMaterial; sm.set_shader_parameter("wave", d[4]); pm.material = sm
		var sea := MeshInstance3D.new(); sea.name = "Sea"; sea.mesh = pm; sea.position = d[1]; sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; sea.extra_cull_margin = 4.0; add_child(sea)
	var cm := _shader("water"); cm.set_shader_parameter("wave", 0.0); cm.set_shader_parameter("scale", 0.30); cm.set_shader_parameter("flow", Vector2(-0.05, 0.0)); cm.set_shader_parameter("foam_w", 0.16); cm.set_shader_parameter("absorb", Vector3(0.9, 0.35, 0.30)); cm.set_shader_parameter("scatter", Color("2c4438")); cm.set_shader_parameter("deep", Color("14261f")); _waters.append(cm)
	_ribbon(data["creek"], 4.6, cm); _ribbon(data["frozen"], 4.6, _mats["Ice"])
	var e: Array = data["creek"][-1]
	_waterfall(Vector3(e[0] - 0.4, e[1], e[2]), PI * 0.5, 8.0, e[1] + 0.6)

var _beam: Node3D
var _beam_mats: Array = []
func _place_special(parent: Node3D, kit: String, list: Array) -> bool:
	if kit == "sky_gate":
		for e in list: _place_gate(parent, _xf(e))
		return true
	if kit == "lighthouse2":
		_beam = Node3D.new(); _beam.position = Vector3(list[0][0], list[0][1] + 23.7, list[0][2]); add_child(_beam)
		for i in 2:
			var c := _light_cone(150.0, 0.9, 11.0, 0.3); c.rotation.y = PI * i; _beam.add_child(c); _beam_mats.append(c.material_override)
	return false

func _process(dt: float) -> void:
	super(dt)
	if _beam: _beam.rotation.y += dt * 0.35

func _zone_weights(p: Vector3) -> Vector3:   # x north, y arena, z south
	return Vector3(smoothstep(-92.0, -175.0, p.z), smoothstep(-350.0, -376.0, p.z), smoothstep(80.0, 150.0, p.z))

func _tune(m: Dictionary) -> void:   # the pass is colder, paler and closes in
	var n := _w.x; var nt: float = m.night
	m.fog = (m.fog as Color).lerp(Color("b9c6d2") * lerpf(1.0, 0.18, nt), n * 0.7); m.haze = (m.haze as Color).lerp(Color("c5d0da") * lerpf(1.0, 0.2, nt), n * 0.6); m.bounce = (m.bounce as Color).lerp(Color("a8b6c6") * lerpf(1.0, 0.3, nt), n * 0.7); m.sun = (m.sun as Color).lerp(Color("f4f3f0") * lerpf(1.0, 0.8, nt), n * 0.5)
	m.fog_begin = lerpf(m.fog_begin, 12.0, n); m.fog_end = lerpf(m.fog_end, minf(m.fog_end, 420.0), n); m.fog_max = lerpf(m.fog_max, 0.92, n)
	m.aurora = n * nt * (1.0 - float(m.over)); m.shafts *= 1.0 - n * 0.6; m.sun_energy *= lerpf(1.0, 0.85, n); m.flakes = 0.10 * n if _wx != "snow" else 0.0

func _make_particles() -> void:
	super()
	_fx["leaves"] = _particles(26, 9.0, Vector3(20, 6, 20), Vector3(1.1, -0.45, 0.45), 0.6, 0.045, [Color("7a6a2a"), Color("a0702c"), Color("5a6330")], 1.2, 180.0, 0.0, false)
	_fx["fireflies"] = _particles(60, 7.0, Vector3(20, 2.2, 20), Vector3(0, 0.12, 0), 0.4, 0.020, [Color(1.6, 1.8, 0.5), Color(1.9, 1.6, 0.5)], 1.6, 0.0, 2.5)

func _fx_state(m: Dictionary, lamp: float) -> void:
	_emit("motes", _w.x < 0.5 and _wx_now[3] < 0.1); _emit("leaves", _w.x < 0.4); _emit("fireflies", _w.z > 0.3 and lamp > 0.6 and _wx_now[3] < 0.1)
	for b in _beam_mats: (b as ShaderMaterial).set_shader_parameter("power", lerpf(0.0, 0.42, smoothstep(0.4, 1.0, lamp)))
