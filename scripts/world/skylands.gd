class_name Skylands
extends MapBase
## The Hesperid Skylands: windswept highland isles above a sea of mist. Built by tools/world/layout_sky.py, kit_isles.py and kit_sky.py.

const MAP_ID := "skylands"
const ISLES := ["nephele", "skylands", "aello_stage"]
const AREAS := [["Arrival Rock", 0, 226, 22], ["The Elder Tree", 0, 100, 24], ["Wind Shrine", -40, 124, 11], ["Nephele", 0, 112, 66], ["The Falls", -112, 58, 42], ["Gnarled Grove", 114, 46, 46], ["High Meadow", 2, -22, 48], ["Bell Isle", -98, -72, 38], ["Fox Isle", 100, -76, 37], ["The Threshold", 0, -122, 30], ["Stage of Aello", 0, -214, 47], ["Crag of Horns", 158, -24, 38]]
var _sea_mat: ShaderMaterial
var _bolts: Array = []
var _bolt_wait := 3.0

func map_name() -> String: return "The Hesperid Skylands"

func _setup() -> void:
	data_dir = DIR + "skylands/"; kind = 1.0; void_y = 20.0; time_of_day = 15.0; _focus = Vector3(0, 63, 233)

func zone_at(p: Vector3) -> String:
	if Vector2(p.x, p.z + 214.0).length() < 47.0: return "aello_stage"
	if Vector2(p.x, p.z - 112.0).length() < 66.0: return "nephele"
	return "skylands"

func area_at(p: Vector3) -> String:
	for a in AREAS:
		if Vector2(p.x - a[1], p.z - a[2]).length() < a[3]: return a[0]
	return "Hesperid Skylands"

func _forecast() -> Array: return ["fair", "overcast", "fair", "clear", "fog", "overcast", "rain"]

func _probe_list() -> Array: return [[Vector3(0, 52, 128), Vector3(110, 40, 90), false], [Vector3(0, 84, -214), Vector3(84, 40, 84), false], [Vector3(158, 65, -24), Vector3(70, 30, 70), false]]

func _meadow() -> Dictionary:
	return {"grass_g": Color("4b5636"), "grass_d": Color("7a704a"), "rock_a": Color("8b8f8c"), "rock_b": Color("6a6f70"), "ring_col": Color("6b5a34"), "ring_glow": Color("5f9ad0"), "ring_power": 0.5, "lush": 0.85}

func _make_ground() -> void:
	var body := StaticBody3D.new(); body.name = "Isles"; body.collision_layer = 1; body.collision_mask = 0; add_child(body)
	for m in _isles():
		var mi := MeshInstance3D.new(); mi.name = m[0]; mi.mesh = m[1]; mi.material_override = _mats["Terrain"]; add_child(mi)
		var cs := CollisionShape3D.new(); var sh := (m[1] as Mesh).create_trimesh_shape(); sh.backface_collision = true; cs.shape = sh; body.add_child(cs)
	var w := _shader("water"); w.set_shader_parameter("wave", 0.0); w.set_shader_parameter("scale", 0.26); w.set_shader_parameter("foam_w", 0.10); w.set_shader_parameter("choppy", 0.4); w.set_shader_parameter("scatter", Color("2c4444")); w.set_shader_parameter("deep", Color("101f24")); _waters.append(w)
	var br := w.duplicate() as ShaderMaterial; br.set_shader_parameter("flow", Vector2(0.05, 0.02)); _waters.append(br)
	for p in data["ponds"]:
		var c := CylinderMesh.new(); c.top_radius = p[3]; c.bottom_radius = p[3]; c.height = 0.02; c.radial_segments = 40; c.cap_bottom = false
		var mi := MeshInstance3D.new(); mi.mesh = c; mi.material_override = w; mi.position = Vector3(p[0], p[1], p[2]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	for i in data["streams"].size(): _ribbon(data["streams"][i], float(data["falls"][i][4]) * 0.5 + 0.7, br)
	for f in data["falls"]: _waterfall(Vector3(f[0], f[1], f[2]), f[3], f[4], f[5], f[6], true)
	var sea := MeshInstance3D.new(); sea.name = "Mist"; var pm := PlaneMesh.new(); pm.size = Vector2(3400, 3400); pm.subdivide_width = 170; pm.subdivide_depth = 170; sea.mesh = pm; sea.position.y = -46.0; sea.extra_cull_margin = 40.0; sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sea_mat = ShaderMaterial.new(); _sea_mat.shader = load("res://shaders/world_cloudsea.gdshader"); sea.material_override = _sea_mat; add_child(sea)

func _isles() -> Array:
	var out := []; var root := (load(data_dir + "isles.glb") as PackedScene).instantiate()
	for mi in root.find_children("*", "MeshInstance3D", true, false): out.append([String(mi.name), (mi as MeshInstance3D).mesh])
	root.free()
	return out

func _place_special(parent: Node3D, kit: String, list: Array) -> bool:
	if kit != "windmill": return false
	for e in list: _place_spinner(parent, kit, e, Vector3(0, 7.4, 2.7), 0.035)
	return true

func _extra() -> void:   # forked lightning behind the stage
	for i in 5:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = i * 7 + 1
		_fork(st, r, Vector3(sin(i * 2.1) * 130.0, 210.0, -330.0 - 90.0 * absf(cos(i * 1.3))), 0.7, 17, true)
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = Color(5.0, 5.5, 8.0); sm.cull_mode = BaseMaterial3D.CULL_DISABLED; sm.disable_fog = true; mi.material_override = sm; mi.visible = false; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); _bolts.append(mi)

func _fork(st: SurfaceTool, r: RandomNumberGenerator, p: Vector3, w: float, n: int, main: bool) -> void:
	for k in n:
		var q := p + Vector3(r.randf_range(-9, 9), -r.randf_range(8, 16), r.randf_range(-3, 3)); var w2 := w * 0.93
		for v in [p + Vector3(-w, 0, 0), p + Vector3(w, 0, 0), q + Vector3(w2, 0, 0), p + Vector3(-w, 0, 0), q + Vector3(w2, 0, 0), q + Vector3(-w2, 0, 0)]: st.add_vertex(v)
		if main and r.randf() < 0.3: _fork(st, r, q, w * 0.45, 5, false)
		p = q; w = w2

func _base_process(dt: float) -> void: super._process(dt)

func _process(dt: float) -> void:
	_base_process(dt)
	if _w.x > 0.4 or _wx_now[1] > 0.8:
		_bolt_wait -= dt
		if _bolt_wait < 0.0: _bolt_wait = randf_range(3.5, 11.0); _flash = randf_range(0.5, 1.0); lightning.emit(_flash); (_bolts[randi() % _bolts.size()] as Node3D).visible = true
	if _flash < 0.35:
		for b in _bolts: (b as Node3D).visible = false

func _zone_weights(p: Vector3) -> Vector3:   # x storm at the stage, y village
	return Vector3(smoothstep(110.0, 48.0, Vector2(p.x, p.z + 214.0).length()), smoothstep(80.0, 50.0, Vector2(p.x, p.z - 112.0).length()), 0)

func _tune(m: Dictionary) -> void:   # high thin air; the weather of the stage is always bad
	var s := _w.x; var nt: float = m.night
	m.sun = (m.sun as Color).lerp(Color("f0eee8"), 0.35); m.fog = (m.fog as Color).lerp(Color("aebcc8") * lerpf(1.0, 0.2, nt), 0.5); m.fog_begin = 60.0; m.fog_end = minf(m.fog_end, 900.0); m.sat = 0.95; m.aurora = 0.5 * nt * (1.0 - s)
	if s > 0.0:
		for k in m.skies: m.skies[k] = m.skies[k] * (1.0 - s)
		m.skies["storm"] = m.skies.get("storm", 0.0) + s; m.sun_energy *= lerpf(1.0, 0.30, s); m.fog = (m.fog as Color).lerp(Color("4a5662") * lerpf(1.0, 0.4, nt), s); m.haze = (m.haze as Color).lerp(Color("55616e") * lerpf(1.0, 0.4, nt), s); m.fog_end = lerpf(m.fog_end, 420.0, s); m.over = maxf(m.over, s); m.shafts *= 1.0 - s; m.sky_energy *= lerpf(1.0, 0.55, s); m.stars *= 1.0 - s; m.moon *= 1.0 - s
	_sea_mat.set_shader_parameter("horizon", m.haze); _sea_mat.set_shader_parameter("light_dir", m.light_dir); _sea_mat.set_shader_parameter("light_col", (m.haze as Color).lerp(m.sun, 0.5)); _sea_mat.set_shader_parameter("shade_col", (m.haze as Color) * 0.55); _sea_mat.set_shader_parameter("power", lerpf(lerpf(1.0, 0.7, m.over), 0.35, nt * 0.6))

func _make_particles() -> void:
	super()
	_fx["leaves"] = _particles(40, 7.0, Vector3(24, 8, 24), Vector3(3.2, -0.4, 1.2), 0.6, 0.040, [Color("6f6a3a"), Color("8a6a34"), Color("55603a")], 1.6, 260.0, 0.0, false)
	_fx["fireflies"] = _particles(40, 7.0, Vector3(20, 3.0, 20), Vector3(0, 0.12, 0), 0.4, 0.018, [Color(1.6, 1.4, 0.7), Color(0.8, 1.5, 1.7)], 1.6, 0.0, 2.5)

func _fx_state(_m: Dictionary, lamp: float) -> void: _emit("fireflies", lamp > 0.6)
