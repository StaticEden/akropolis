class_name Skylands
extends MapBase
## The Hesperid Skylands: floating isles over a sea of clouds. Built by tools/world/layout_sky.py, kit_isles.py and kit_sky.py.

const MAP_ID := "skylands"
const ISLES := ["nephele", "skylands", "aello_stage"]
var _whale: Node3D
var _storm: Node3D
var _storm_mat: ShaderMaterial
var _sea_mat: ShaderMaterial
var _spots: Array = []
var _bolts: Array = []
var _balloons: Array = []

func map_name() -> String: return "The Hesperid Skylands"

func _setup() -> void:
	data_dir = DIR + "skylands/"; kind = 1.0; void_y = 20.0; time_of_day = 15.0; _focus = Vector3(0, 63, 233)

func zone_at(p: Vector3) -> String:
	if Vector2(p.x, p.z + 214.0).length() < 47.0: return "aello_stage"
	if Vector2(p.x, p.z - 112.0).length() < 66.0: return "nephele"
	return "skylands"

func _make_ground() -> void:
	var body := StaticBody3D.new(); body.name = "Isles"; body.collision_layer = 1; body.collision_mask = 0; add_child(body)
	for m in _isles():
		var mi := MeshInstance3D.new(); mi.name = m[0]; mi.mesh = m[1]; mi.material_override = _mats["Terrain"]; add_child(mi)
		var cs := CollisionShape3D.new(); var sh := (m[1] as Mesh).create_trimesh_shape(); sh.backface_collision = true; cs.shape = sh; body.add_child(cs)
	var w := _shader("water"); w.set_shader_parameter("wave", 0.0); w.set_shader_parameter("scale", 0.22); w.set_shader_parameter("foam_w", 0.22); w.set_shader_parameter("clear_m", 0.9); _waters.append(w)
	var br := w.duplicate() as ShaderMaterial; br.set_shader_parameter("flow", Vector2(0.05, 0.02)); _waters.append(br)
	for p in data["ponds"]:
		var c := CylinderMesh.new(); c.top_radius = p[3]; c.bottom_radius = p[3]; c.height = 0.02; c.radial_segments = 40; c.cap_bottom = false
		var mi := MeshInstance3D.new(); mi.mesh = c; mi.material_override = w; mi.position = Vector3(p[0], p[1], p[2]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	for i in data["streams"].size(): _ribbon(data["streams"][i], float(data["falls"][i][4]) * 0.5 + 0.7, br)
	for f in data["falls"]: _waterfall(Vector3(f[0], f[1], f[2]), f[3], f[4], f[5], f[6], true)
	var sea := MeshInstance3D.new(); sea.name = "CloudSea"; var pm := PlaneMesh.new(); pm.size = Vector2(3400, 3400); pm.subdivide_width = 170; pm.subdivide_depth = 170; sea.mesh = pm; sea.position.y = -34.0; sea.extra_cull_margin = 40.0; sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sea_mat = _shader("cloudsea"); sea.material_override = _sea_mat; _cloudy.append(_sea_mat); add_child(sea)

func _isles() -> Array:
	var out := []; var root := (load(data_dir + "isles.glb") as PackedScene).instantiate()
	for mi in root.find_children("*", "MeshInstance3D", true, false): out.append([String(mi.name), (mi as MeshInstance3D).mesh])
	root.free()
	return out

func _place_special(parent: Node3D, kit: String, list: Array) -> bool:
	match kit:
		"windmill":
			for e in list: _place_spinner(parent, kit, e, Vector3(0, 7.4, 2.7), 0.06)
			return true
		"pinwheel":
			for e in list: _place_spinner(parent, kit, e, Vector3(0, 3.75, 0.14), 0.22)
			return true
		"sky_balloon":
			for e in list:
				var n := Node3D.new(); n.transform = _xf(e); parent.add_child(n); _balloons.append([n, n.position.y, float(e[0])])
				for m in _mesh_of(kit): var mi := MeshInstance3D.new(); mi.mesh = m[1]; n.add_child(mi)
			return true
	return false

func _extra() -> void:
	# the whale that carries a garden: one slow lap around the archipelago
	_whale = Node3D.new(); add_child(_whale)
	for m in _mesh_of("whale"): var mi := MeshInstance3D.new(); mi.mesh = m[1]; _whale.add_child(mi)
	# the storm that stands around the stage
	_storm = Node3D.new(); _storm.position = Vector3(0, data["stage"][2], -222); add_child(_storm); _storm_mat = (_mats["Cloud"] as ShaderMaterial).duplicate(); _storm_mat.set_shader_parameter("violet", 0.85); _cloudy.append(_storm_mat)
	for i in 26:
		var a := TAU * i / 26.0; var r := 78.0 + 14.0 * sin(i * 2.3); var s := 1.7 + 0.7 * sin(i * 1.7)
		for m in _mesh_of("cloud_%d" % (i % 3)):
			var mi := MeshInstance3D.new(); mi.mesh = m[1]; mi.material_override = _storm_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.transform = Transform3D(Basis(Vector3.UP, -a + PI * 0.5).scaled(Vector3.ONE * s), Vector3(cos(a) * r, -16.0 + 7.0 * sin(i * 3.1) + (0.0 if i % 2 else -8.0), sin(a) * r)); _storm.add_child(mi)
	for i in 6:
		var c := _light_cone(120.0, 0.5, 9.0, 0.35); c.position = Vector3((i - 2.5) * 11.0, data["stage"][2] + 14.0, -238.0); (c.material_override as ShaderMaterial).set_shader_parameter("col", Color("7ff0ff") if i % 2 else Color("ff9ad8")); add_child(c); _spots.append(c)
	for i in 5:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var p := Vector3(sin(i * 2.1) * 60.0, 150.0, -235.0 - 30.0 * absf(cos(i * 1.3))); var w := 1.1
		for k in 7:
			var q := p + Vector3(sin(k * 5.3 + i * 2.0) * 7.0, -13.0, cos(k * 3.1 + i) * 3.0); var w2 := w * 0.82
			for v in [p + Vector3(-w, 0, 0), p + Vector3(w, 0, 0), q + Vector3(w2, 0, 0), p + Vector3(-w, 0, 0), q + Vector3(w2, 0, 0), q + Vector3(-w2, 0, 0)]: st.add_vertex(v)
			p = q; w = w2
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = Color(1.6, 1.5, 2.0); sm.cull_mode = BaseMaterial3D.CULL_DISABLED; sm.disable_fog = true; mi.material_override = sm; mi.visible = false; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); _bolts.append(mi)

func _base_process(dt: float) -> void: super._process(dt)

func _process(dt: float) -> void:
	_base_process(dt)
	var a := -2.25 + _t * 0.0085; _whale.position = Vector3(sin(a) * 235.0, 72.0 + sin(_t * 0.22) * 6.0, -5.0 + cos(a) * 310.0); _whale.rotation = Vector3(sin(_t * 0.22 + 0.8) * 0.05, a + PI * 0.5, 0.06 * sin(_t * 0.17))
	_storm.rotation.y -= dt * 0.012
	for i in _spots.size(): var c: Node3D = _spots[i]; c.basis = Basis.from_euler(Vector3(-PI * 0.5 + 0.35 * sin(_t * 0.35 + i * 1.3), 0.5 * sin(_t * 0.27 + i * 2.1), 0))
	for b in _balloons: (b[0] as Node3D).position.y = b[1] + sin(_t * 0.4 + b[2]) * 1.6; (b[0] as Node3D).rotation.y += dt * 0.03
	for i in _bolts.size(): (_bolts[i] as Node3D).visible = fposmod(_t * 0.31 + i * 0.37, 1.7) < 0.05 or fposmod(_t * 0.31 + i * 0.37 - 0.08, 1.7) < 0.03

func _zone_weights(p: Vector3) -> Vector3:   # x storm at the stage, y village
	return Vector3(smoothstep(110.0, 48.0, Vector2(p.x, p.z + 214.0).length()), smoothstep(80.0, 50.0, Vector2(p.x, p.z - 112.0).length()), 0)

func _tune(m: Dictionary) -> void:
	var s := _w.x; var nt: float = m.night
	for k in [["zenith", "1c66e0", 0.7], ["middle", "55b8fa", 0.6], ["horizon", "dff5ff", 0.75], ["fog", "bfe6ff", 0.7]]: m[k[0]] = (m[k[0]] as Color).lerp(Color(k[1]) * lerpf(1.0, 0.45, nt), k[2] * (1.0 - nt * 0.6))
	for k in [["zenith", "3a2a9c"], ["middle", "8a62d8"], ["horizon", "f3bfe6"], ["fog", "b99be8"], ["c_mid", "c9b0f0"], ["c_deep", "7a62c8"], ["ambient", "7c70cc"], ["sky_amb", "b9a6f4"]]: m[k[0]] = (m[k[0]] as Color).lerp(Color(k[1]) * lerpf(1.0, 0.6, nt), s * 0.85)
	m.ranges = 0.0; m.fog_begin = 90.0; m.fog_end = 1100.0; m.fog_max = 0.65; m.sun_energy *= lerpf(1.0, 0.9, s); m.aurora = 0.8

func _make_particles() -> void:
	super()
	_fx["petals"] = _particles(260, 11.0, Vector3(26, 9, 26), Vector3(1.0, -0.55, 0.4), 0.6, 0.070, [Color("ffc4dc"), Color("ffe3ee"), Color("ff9fc6"), Color("fff6fa")], 1.3)
	_fx["fireflies"] = _particles(70, 7.0, Vector3(20, 3.0, 20), Vector3(0, 0.12, 0), 0.4, 0.045, [Color(1.8, 1.5, 0.8), Color(0.9, 1.8, 1.9)], 1.6)

func _fx_state(_m: Dictionary, lamp: float) -> void: _emit("fireflies", lamp > 0.6)
