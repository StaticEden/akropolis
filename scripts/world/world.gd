class_name World
extends MapBase
## Akropolis: city on the cliff, southern groves, northern pass and the arena. North is -Z.
## Terrain and placement come from tools/world/layout.py, markers are baked into scenes/world.tscn.

const MAP_ID := "akropolis"
const ZONES := ["akropolis", "southern_groves", "northern_pass", "kolossus_arena"]

func map_name() -> String: return "Akropolis"

func zone_at(p: Vector3) -> String:
	if Vector2(p.x, p.z + 400.0).length() < 33.0: return "kolossus_arena"
	if p.z < -90.0: return "northern_pass"
	if p.z > 92.0: return "southern_groves"
	return "akropolis"

func _make_ground() -> void:
	_make_terrain()
	_make_water()

func _make_water() -> void:
	var sea := MeshInstance3D.new(); sea.name = "Sea"
	var pm := PlaneMesh.new(); pm.size = Vector2(2400, 3000); pm.subdivide_width = 160; pm.subdivide_depth = 200
	var m := _shader("water"); m.set_shader_parameter("foam_w", 2.4); m.set_shader_parameter("clear_m", 5.0); pm.material = m; _waters.append(m)
	sea.mesh = pm; sea.position = Vector3(1180, 0, 0); sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(sea)
	var cm := _shader("water"); cm.set_shader_parameter("wave", 0.0); cm.set_shader_parameter("scale", 0.20); cm.set_shader_parameter("flow", Vector2(-0.05, 0.0)); cm.set_shader_parameter("foam_w", 0.30); cm.set_shader_parameter("clear_m", 1.1); _waters.append(cm)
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
			var c := _light_cone(150.0, 1.1, 13.0, 0.3); c.rotation.y = PI * i; _beam.add_child(c); _beam_mats.append(c.material_override)
	return false

func _extra() -> void:   # a pillar of light from the temple roof up to the great sky gate
	var c := _light_cone(17.0, 0.6, 5.2, 0.35); c.rotation.x = -PI * 0.5; c.position = Vector3(0, 50.0, -49.0); (c.material_override as ShaderMaterial).set_shader_parameter("col", Color("8fe4ff")); add_child(c)

func _process(dt: float) -> void:
	super(dt)
	if _beam: _beam.rotation.y += dt * 0.35

func _zone_weights(p: Vector3) -> Vector3:   # x north, y arena, z south
	return Vector3(smoothstep(-92.0, -175.0, p.z), smoothstep(-350.0, -376.0, p.z), smoothstep(80.0, 150.0, p.z))

func _tune(m: Dictionary) -> void:
	var n := _w.x; var a := _w.y; var nt: float = m.night
	for k in [["zenith", "2f63c8", 0.5], ["middle", "7fb8f0", 0.6], ["horizon", "dcefff", 0.7], ["fog", "bfdcfa", 0.8], ["ambient", "7f90dc", 0.6], ["sky_amb", "b4d4ff", 0.6]]:
		m[k[0]] = (m[k[0]] as Color).lerp(Color(k[1]) * lerpf(1.0, 0.42, nt), n * k[2] * (1.0 - nt * 0.5))
	m.fog_begin = lerpf(m.fog_begin, 22.0, n); m.fog_end = lerpf(lerpf(m.fog_end, 420.0, n), 520.0, a)
	m.aurora = n; m.shafts *= 1.0 - n * 0.6; m.sun_energy *= lerpf(1.0, 0.94, n)

func _make_particles() -> void:
	super()
	_fx["snow"] = _particles(900, 6.0, Vector3(24, 9, 24), Vector3(-0.8, -1.7, 0.5), 0.6, 0.040, [Color("ffffff"), Color("e4f0ff")], 0.7)
	_fx["petals"] = _particles(110, 10.0, Vector3(20, 6, 20), Vector3(1.1, -0.45, 0.45), 0.6, 0.065, [Color("ffc4dc"), Color("ffe3ee"), Color("ff9fc6"), Color("fff6e0")], 1.2)
	_fx["leaves"] = _particles(60, 9.0, Vector3(20, 6, 20), Vector3(1.1, -0.45, 0.45), 0.6, 0.080, [Color("a8d850"), Color("f0d860"), Color("6cba54")], 1.2)
	_fx["fireflies"] = _particles(80, 7.0, Vector3(20, 2.2, 20), Vector3(0, 0.12, 0), 0.4, 0.045, [Color(1.6, 2.0, 0.7), Color(2.0, 1.8, 0.7)], 1.6)

func _fx_state(m: Dictionary, lamp: float) -> void:
	_emit("snow", _w.x > 0.25); _emit("motes", _w.x < 0.5); _emit("petals", _w.x < 0.5); _emit("leaves", _w.z > 0.3); _emit("fireflies", _w.z > 0.3 and lamp > 0.6)
	for b in _beam_mats: (b as ShaderMaterial).set_shader_parameter("power", lerpf(0.10, 0.75, lamp))
	if _fx["fireflies"].has_meta("pm"): (_fx["fireflies"].get_meta("pm") as ShaderMaterial).set_shader_parameter("bright", 1.0)
