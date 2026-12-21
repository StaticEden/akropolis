class_name World
extends Node3D
## The whole map: terrain, city, groves, pass and arena, built from assets/models/world/layout.json.
## North is -Z. Markers are baked into scenes/world.tscn, everything else is assembled in _ready().

const DIR := "res://assets/models/world/"
const CELL := 48.0
const CHUNK := 64
const TREES := {olive_0 = "olive_far", olive_1 = "olive_far", olive_2 = "olive_far", cypress_0 = "cypress_far", cypress_1 = "cypress_far", pine_0 = "pine_far", pine_1 = "pine_far", pine_2 = "pine_far"}
const PLANTS := ["bush_a", "bush_b", "lavender", "poppy", "vine_row", "rock_s0", "rock_s1", "rock_m0", "rock_m1", "rock_l0", "ice_0", "ice_1", "dead_tree"]
const NO_SHADOW := ["lavender", "poppy", "rock_s0", "rock_s1", "wet_marble", "laundry"]
const ZONES := ["akropolis", "southern_groves", "northern_pass", "kolossus_arena"]

var time_of_day := 17.5
var heights := PackedFloat32Array()
var ox := 0.0
var oz := 0.0
var nx := 0
var nz := 0

var _decks: Array = []
var _mats := {}
var _kits := {}
var _solid: StaticBody3D
var _env: Environment
var _sky: ShaderMaterial
var _sun: DirectionalLight3D
var _lamps: Array = []
var _rings: Array = []
var _grass: Array = []
var _fx := {}
var _night := 0.0
var _focus := Vector3(0, 26, 27)
var _w := Vector3.ZERO  # blend weights: x north, y arena, z south
var _t := 0.0
var _last_grass := Vector2(1e9, 1e9)
var _dirty := true

func _ready() -> void:
	var data: Dictionary = (load(DIR + "layout.json") as JSON).data
	ox = data["origin"][0]; oz = data["origin"][1]; nx = int(data["origin"][2]); nz = int(data["origin"][3])
	heights = (load(DIR + "tex/height.res") as Image).get_data().to_float32_array()
	_decks = data["decks"]
	_make_materials()
	_make_environment()
	_make_terrain()
	_make_water(data)
	_place(data)
	_make_colliders(data)
	_make_lamps(data["lights"])
	_make_grass()
	_make_particles()
	var sp := get_node_or_null("Markers/PlayerSpawn") as Node3D
	if sp: _focus = sp.position
	set_time_of_day(time_of_day)
	_blend(1.0)

# ---------------------------------------------------------------- public API
func ground_height(x: float, z: float) -> float:
	var y := terrain_height(x, z)
	for d in _decks:
		var dx: float = x - d[0]
		var dz: float = z - d[1]
		if absf(dx) + absf(dz) > d[2] + d[3] + 1.0: continue
		var c := cos(d[4]); var s := sin(d[4])
		var u := dx * c - dz * s
		var v := dx * s + dz * c
		if absf(u) <= d[2] and absf(v) <= d[3]: y = maxf(y, lerpf(d[5], d[6], (v + d[3]) / (2.0 * d[3])))
	return y

func terrain_height(x: float, z: float) -> float:
	var fx := clampf(x - ox, 0.0, nx - 1.001)
	var fz := clampf(z - oz, 0.0, nz - 1.001)
	var i := int(fx); var j := int(fz)
	var u := fx - i; var v := fz - j
	var k := j * nx + i
	var b := heights[k + 1]; var c := heights[k + nx]
	if u + v <= 1.0:
		var a := heights[k]
		return a + (b - a) * u + (c - a) * v
	var d := heights[k + nx + 1]
	return d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v)

func zone_at(p: Vector3) -> String:
	if Vector2(p.x, p.z + 400.0).length() < 33.0: return "kolossus_arena"
	if p.z < -90.0: return "northern_pass"
	if p.z > 92.0: return "southern_groves"
	return "akropolis"

func set_time_of_day(h: float) -> void:
	time_of_day = fposmod(h, 24.0)
	var t := (time_of_day - 6.0) / 12.0 * PI
	var up := sin(t)
	_night = smoothstep(0.10, -0.10, up)
	_dirty = true

## Call every physics frame with the player position. Cheap when nothing changes.
func update_player(p: Vector3) -> void:
	_focus = p

# ---------------------------------------------------------------- per frame
func _process(dt: float) -> void:
	_t += dt
	for r in _rings:
		var n: Node3D = r[0]
		n.rotation = r[1] + r[2] * _t
		n.position.y = r[3] + sin(_t * 0.9 + r[4]) * 0.10
	_blend(1.0 - exp(-dt * 1.4))
	for k in _fx: (_fx[k] as Node3D).global_position = _focus + Vector3(0, 9.0 if k == "snow" else 3.0, 0)
	_move_grass()
	for l in _lamps:
		if l[2]: (l[0] as OmniLight3D).light_energy = l[1] * _lamp_power() * (0.85 + 0.15 * sin(_t * 9.0 + l[3]) * sin(_t * 5.7 + l[3] * 2.0))

func _lamp_power() -> float:
	return lerpf(0.25, 1.0, smoothstep(16.0, 18.5, time_of_day) if time_of_day > 12.0 else 1.0 - smoothstep(5.5, 7.5, time_of_day))

func _blend(k: float) -> void:
	var z := _focus.z
	var target := Vector3(smoothstep(-92.0, -175.0, z), smoothstep(-350.0, -376.0, z), smoothstep(80.0, 150.0, z))
	if not _dirty and _w.distance_squared_to(target) < 1e-6: return
	_w = target if _dirty and k >= 1.0 else _w.lerp(target, k)
	_dirty = false
	var n := _w.x; var a := _w.y; var s := _w.z
	var t := (time_of_day - 6.0) / 12.0 * PI
	var up := sin(t); var day := smoothstep(-0.08, 0.25, up); var gold := (1.0 - smoothstep(0.25, 0.75, up)) * day
	var elev := pow(maxf(up, 0.0), 0.55) * 1.0
	var sun_dir := Vector3(cos(t) * 0.80, maxf(elev, 0.05) if up > 0.0 else 0.7, 0.66).normalized()
	if up <= 0.0: sun_dir = Vector3(0.45, 0.75, 0.5).normalized()
	_sun.basis = Basis.looking_at(-sun_dir, Vector3.UP)
	var sc := Color(1.0, 0.95, 0.86).lerp(Color(1.0, 0.70, 0.40), gold)
	sc = Color(0.45, 0.58, 0.95).lerp(sc, day)
	_sun.light_color = sc.lerp(Color(0.80, 0.86, 1.0), n * 0.62)
	_sun.light_energy = lerpf(0.30, lerpf(2.9, 2.7, gold), day) * lerpf(1.0, 0.62, n) * lerpf(1.0, 0.9, a)
	var zen := Color(0.012, 0.022, 0.06).lerp(Color(0.13, 0.31, 0.62).lerp(Color(0.15, 0.27, 0.52), gold), day)
	var hor := Color(0.03, 0.05, 0.11).lerp(Color(0.62, 0.76, 0.88).lerp(Color(1.0, 0.63, 0.34), gold), day)
	var haze := Color(0.03, 0.045, 0.10).lerp(Color(0.62, 0.74, 0.85).lerp(Color(0.66, 0.56, 0.62), gold), day)
	var cold := Color(0.05, 0.07, 0.12).lerp(Color(0.60, 0.68, 0.80), day)
	_sky.set_shader_parameter("zenith", zen.lerp(cold * 0.8, n * 0.55)); _sky.set_shader_parameter("horizon", hor.lerp(cold, n * 0.6)); _sky.set_shader_parameter("haze", haze.lerp(cold, n * 0.8))
	_sky.set_shader_parameter("sun_col", sc); _sky.set_shader_parameter("sun_dir", sun_dir); _sky.set_shader_parameter("night", 1.0 - day)
	_sky.set_shader_parameter("overcast", n * 0.55 * (1.0 - a * 0.4)); _sky.set_shader_parameter("cloud", lerpf(0.5, 0.95, n))
	_env.ambient_light_energy = lerpf(0.55, lerpf(1.0, 1.15, n), day)
	_env.ambient_light_color = Color(0.16, 0.20, 0.36).lerp(Color(0.62, 0.62, 0.80), day)
	var fog := haze.lerp(hor, 0.35).lerp(cold, n)
	_env.fog_light_color = fog
	_env.fog_density = lerpf(lerpf(0.0011, 0.0014, s), 0.0085, n) * lerpf(1.0, 0.55, a)
	_env.fog_sun_scatter = lerpf(0.22, 0.05, n)
	_env.fog_aerial_perspective = lerpf(0.55, 0.15, n)
	_env.fog_sky_affect = lerpf(0.0, 0.55, n)
	_env.volumetric_fog_density = lerpf(lerpf(0.0035, 0.0045, s), 0.011, n)
	_env.volumetric_fog_albedo = Color(1.0, 0.88, 0.74).lerp(Color(0.80, 0.87, 0.98), n)
	_env.glow_intensity = lerpf(0.55, 0.75, 1.0 - day)
	_env.adjustment_saturation = lerpf(1.12, 1.02, n)
	var lp := _lamp_power()
	for m in ["Glow", "Terrain"]: (_mats[m] as ShaderMaterial).set_shader_parameter("lamp", lp)
	for l in _lamps:
		if not l[2]: (l[0] as OmniLight3D).light_energy = l[1] * lp
	(_fx["snow"] as GPUParticles3D).emitting = n > 0.25; (_fx["snow"] as GPUParticles3D).amount_ratio = clampf(n, 0.05, 1.0)
	(_fx["motes"] as GPUParticles3D).emitting = n < 0.5
	(_fx["leaves"] as GPUParticles3D).emitting = s > 0.3
	(_fx["fireflies"] as GPUParticles3D).emitting = s > 0.3 and lp > 0.6

# ---------------------------------------------------------------- materials
func _shader(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_%s.gdshader" % n)
	for u in m.shader.get_shader_uniform_list():
		if u["name"] == "tex_alb": m.set_shader_parameter("tex_alb", _mats["_alb"])
		elif u["name"] == "tex_nrm": m.set_shader_parameter("tex_nrm", _mats["_nrm"])
		elif u["name"] == "height_map": m.set_shader_parameter("height_map", _mats["_height"])
		elif u["name"] == "splat_map": m.set_shader_parameter("splat_map", _mats["_splat"])
		elif u["name"] == "normal_map": m.set_shader_parameter("normal_map", _mats["_tnormal"])
	return m

func _make_materials() -> void:
	_mats["_alb"] = load(DIR + "tex/alb.res"); _mats["_nrm"] = load(DIR + "tex/nrm.res")
	_mats["_height"] = ImageTexture.create_from_image(load(DIR + "tex/height.res") as Image)
	_mats["_splat"] = load(DIR + "tex/splat.res"); _mats["_tnormal"] = load(DIR + "tex/tnormal.res")
	_mats["Solid"] = _shader("solid"); _mats["Terrain"] = _shader("terrain"); _mats["Cloth"] = _shader("cloth"); _mats["Glow"] = _shader("glow"); _mats["Ice"] = _shader("ice"); _mats["Fall"] = _shader("fall")
	for l in ["olive", "broad", "pine", "cypress", "lavender", "poppy"]:
		var m := _shader("foliage"); m.set_shader_parameter("leaf", load(DIR + "tex/leaf_%s.res" % l))
		m.set_shader_parameter("sway", {olive = 0.05, broad = 0.05, pine = 0.03, cypress = 0.022, lavender = 0.13, poppy = 0.15}[l])
		m.set_shader_parameter("snowy", 1.0 if l == "pine" else 0.6)
		if l == "pine" or l == "cypress": m.set_shader_parameter("back", Color(0.16, 0.24, 0.08))
		_mats["Leaf_" + l] = m
	var w := _shader("water"); w.set_shader_parameter("wave", 0.0); w.set_shader_parameter("scale", 0.35); w.set_shader_parameter("foam_w", 0.12); w.set_shader_parameter("clear_m", 1.6)
	_mats["Water"] = w

func _mesh_of(kit: String) -> Array:  # [[name, Mesh], ...]
	if _kits.has(kit): return _kits[kit]
	var out: Array = []
	var ps := load(DIR + kit + ".glb") as PackedScene
	if ps == null:
		push_error("World kit missing: " + kit); _kits[kit] = out; return out
	var root := ps.instantiate()
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var m: Mesh = (mi as MeshInstance3D).mesh
		for i in m.get_surface_count():
			var sm := m.surface_get_material(i)
			var key := sm.resource_name if sm else "Solid"
			if _mats.has(key): m.surface_set_material(i, _mats[key])
		out.append([String(mi.name), m])
	root.free()
	_kits[kit] = out
	return out

# ---------------------------------------------------------------- terrain
func _grid(step: int) -> ArrayMesh:
	var n := CHUNK / step; var v := PackedVector3Array(); var idx := PackedInt32Array()
	for j in n + 1:
		for i in n + 1: v.append(Vector3(i * step, 0, j * step))
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			idx.append_array([a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1])
	var border: Array[int] = []
	for i in n: border.append(i)
	for j in n: border.append(j * (n + 1) + n)
	for i in n: border.append(n * (n + 1) + n - i)
	for j in n: border.append((n - j) * (n + 1))
	var base := v.size()
	for b in border: v.append(v[b] + Vector3(0, -3, 0))
	for q in border.size():
		var q2 := (q + 1) % border.size()
		idx.append_array([border[q], base + q, border[q2], border[q2], base + q, base + q2])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); m.surface_set_material(0, _mats["Terrain"])
	return m

func _make_terrain() -> void:
	var root := Node3D.new(); root.name = "Terrain"; add_child(root)
	var body := StaticBody3D.new(); body.name = "TerrainBody"; body.collision_layer = 1; body.collision_mask = 0; root.add_child(body)
	var lods := [[_grid(1), 0.0, 110.0], [_grid(2), 110.0, 230.0], [_grid(4), 230.0, 0.0]]
	for cz in (nz - 1) / CHUNK:
		for cx in (nx - 1) / CHUNK:
			var lo := 1e9; var hi := -1e9
			var h := PackedFloat32Array(); h.resize((CHUNK + 1) * (CHUNK + 1))
			for j in CHUNK + 1:
				var row := (cz * CHUNK + j) * nx + cx * CHUNK
				for i in CHUNK + 1:
					var y := heights[row + i]; h[j * (CHUNK + 1) + i] = y; lo = minf(lo, y); hi = maxf(hi, y)
			if hi < -4.0: continue
			var p := Vector3(ox + cx * CHUNK, 0, oz + cz * CHUNK)
			for l in lods:
				var mi := MeshInstance3D.new(); mi.mesh = l[0]; mi.position = p
				mi.custom_aabb = AABB(Vector3(0, lo - 3.0, 0), Vector3(CHUNK, hi - lo + 3.0, CHUNK)); mi.visibility_range_begin = l[1]; mi.visibility_range_end = l[2]
				root.add_child(mi)
			var hs := HeightMapShape3D.new(); hs.map_width = CHUNK + 1; hs.map_depth = CHUNK + 1; hs.map_data = h
			var c := CollisionShape3D.new(); c.shape = hs; c.position = p + Vector3(CHUNK * 0.5, 0, CHUNK * 0.5); body.add_child(c)

func _make_water(data: Dictionary) -> void:
	var sea := MeshInstance3D.new(); sea.name = "Sea"
	var pm := PlaneMesh.new(); pm.size = Vector2(2400, 3000); pm.subdivide_width = 160; pm.subdivide_depth = 200
	var m := _shader("water"); pm.material = m; sea.mesh = pm; sea.position = Vector3(1180, 0, 0); sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(sea)
	for k in ["creek", "frozen"]:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var pts: Array = data[k]
		for i in pts.size():
			var a: Array = pts[maxi(i - 1, 0)]; var b: Array = pts[mini(i + 1, pts.size() - 1)]
			var t := Vector3(b[0] - a[0], 0, b[2] - a[2]).normalized(); var n := Vector3(-t.z, 0, t.x) * 4.6
			var c := Vector3(pts[i][0], pts[i][1], pts[i][2])
			for s in [-1.0, 1.0]:
				st.set_normal(Vector3.UP); st.set_color(Color(0.55, 0.78, 0.90, 1.0)); st.set_uv(Vector2(s, i * 0.5)); st.add_vertex(c + n * s)
			if i > 0:
				var q := i * 2
				for x in [q - 2, q, q - 1, q - 1, q, q + 1]: st.add_index(x)
		var mi := MeshInstance3D.new(); mi.name = k; mi.mesh = st.commit(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if k == "creek":
			var cm := _shader("water"); cm.set_shader_parameter("wave", 0.0); cm.set_shader_parameter("scale", 0.16); cm.set_shader_parameter("flow", Vector2(-0.045, 0.0)); cm.set_shader_parameter("foam_w", 0.22); cm.set_shader_parameter("clear_m", 1.4)
			cm.set_shader_parameter("deep", Color(0.05, 0.22, 0.20)); cm.set_shader_parameter("shallow", Color(0.22, 0.42, 0.34)); mi.material_override = cm
		else: mi.material_override = _mats["Ice"]
		add_child(mi)
		if k == "creek":  # the creek leaves over the sea cliff
			var e: Array = pts[-1]; var fs := SurfaceTool.new(); fs.begin(Mesh.PRIMITIVE_TRIANGLES)
			for i in 9:
				var v := i / 8.0
				for s in [-1.0, 1.0]:
					fs.set_normal(Vector3(1, 0.3, 0).normalized()); fs.set_uv(Vector2(s * 4.0, v * 11.0)); fs.add_vertex(Vector3(e[0] - 0.4 + 6.5 * sqrt(v), e[1] + 0.05 - (e[1] + 0.6) * v * v, e[2] + s * 4.0))
				if i > 0:
					var q := i * 2
					for x in [q - 2, q - 1, q, q - 1, q + 1, q]: fs.add_index(x)
			var fm := MeshInstance3D.new(); fm.mesh = fs.commit(); fm.material_override = _mats["Fall"]; fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(fm)

# ---------------------------------------------------------------- placement
func _xf(e: Array) -> Transform3D:
	var b := Basis(Vector3.UP, e[3])
	if e.size() > 6: b = b * Basis(Vector3.RIGHT, e[6])
	return Transform3D(b.scaled_local(Vector3(e[4] * (e[5] if e.size() > 5 else 1.0), e[4], e[4])), Vector3(e[0], e[1], e[2]))

func _place(data: Dictionary) -> void:
	var arch := Node3D.new(); arch.name = "Architecture"; add_child(arch)
	var nat := Node3D.new(); nat.name = "Nature"; add_child(nat)
	var cells := {}
	for kit: String in data["kits"]:
		var list: Array = data["kits"][kit]
		if kit == "aetherstone":
			for e in list: _place_stone(arch, e)
			continue
		if TREES.has(kit) or kit in PLANTS:
			for e in list:
				var key := Vector2i(floori(e[0] / CELL), floori(e[2] / CELL)); var x := _xf(e)
				_cell(cells, kit, key).append(x)
				if TREES.has(kit): _cell(cells, TREES[kit], key).append(x)
			continue
		var meshes := _mesh_of(kit)
		for e in list:
			var x := _xf(e)
			for m in meshes:
				var mi := MeshInstance3D.new(); mi.mesh = m[1]; mi.transform = x
				var size := (m[1] as Mesh).get_aabb().size.length() * float(e[4])
				if size < 14.0: mi.visibility_range_end = clampf(size * 48.0, 70.0, 420.0); mi.visibility_range_end_margin = 4.0
				if kit in NO_SHADOW: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				arch.add_child(mi)
	var far_kits := TREES.values()
	for kit: String in cells:
		for m in _mesh_of(kit):
			for key: Vector2i in cells[kit]:
				var xs: Array = cells[kit][key]
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m[1]; mm.instance_count = xs.size()
				var c := Vector3((key.x + 0.5) * CELL, 0, (key.y + 0.5) * CELL); c.y = terrain_height(c.x, c.z)
				for i in xs.size(): mm.set_instance_transform(i, Transform3D(xs[i].basis, xs[i].origin - c))
				var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = c; nat.add_child(mi)
				if kit in far_kits: mi.visibility_range_begin = 72.0
				elif TREES.has(kit): mi.visibility_range_end = 72.0
				elif kit in ["lavender", "poppy", "rock_s0", "rock_s1"]: mi.visibility_range_end = 95.0
				elif kit in ["bush_a", "bush_b", "vine_row"]: mi.visibility_range_end = 190.0
				if kit in NO_SHADOW: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _cell(cells: Dictionary, kit: String, key: Vector2i) -> Array:
	if not cells.has(kit): cells[kit] = {}
	if not cells[kit].has(key): cells[kit][key] = []
	return cells[kit][key]

func _place_stone(parent: Node3D, e: Array) -> void:
	var root := Node3D.new(); root.transform = _xf(e); parent.add_child(root)
	var cfg := {ring_a = [Vector3(1.25, 0, 0.15), Vector3(0.10, 0.45, 0), 3.35], ring_b = [Vector3(0.5, 0.6, 0.9), Vector3(-0.35, 0.2, 0.30), 3.35], ring_c = [Vector3(1.0, 0.2, 1.4), Vector3(0.5, -0.45, 0.2), 3.35], seed = [Vector3.ZERO, Vector3(0, 0.6, 0), 3.25]}
	for m in _mesh_of("aetherstone"):
		var mi := MeshInstance3D.new(); mi.mesh = m[1]; root.add_child(mi)
		if cfg.has(m[0]): mi.position.y = cfg[m[0]][2]; _rings.append([mi, cfg[m[0]][0], cfg[m[0]][1], cfg[m[0]][2], float(e[0])])

# ---------------------------------------------------------------- collision
func _make_colliders(data: Dictionary) -> void:
	_solid = StaticBody3D.new(); _solid.name = "Solid"; _solid.collision_layer = 1; _solid.collision_mask = 0; add_child(_solid)
	var cols: Dictionary = data["colliders"]
	for kit: String in cols:
		for e in data["kits"][kit]:
			var x := _xf(e); var s: float = e[4]; var sx: float = e[5] if e.size() > 5 else 1.0
			var rot := Transform3D(x.basis.orthonormalized(), x.origin)
			for c in cols[kit]:
				var p := Vector3(c[1] * s * sx, c[2] * s, c[3] * s)
				if c[0] == "b":
					var b := Basis(Vector3.UP, c[7]) * Basis(Vector3.RIGHT, c[8])
					_add_box(rot * Transform3D(b, p), Vector3(c[4] * s * sx, c[5] * s, c[6] * s))
				else:
					var cy := CylinderShape3D.new(); cy.radius = c[4] * s; cy.height = c[5] * s
					var n := CollisionShape3D.new(); n.shape = cy; n.transform = rot * Transform3D(Basis(), p); _solid.add_child(n)
	for kit in TREES:
		for e in data["kits"].get(kit, []):
			if absf(e[0]) > 178.0: continue
			var cy := CylinderShape3D.new(); cy.radius = (0.38 if kit.begins_with("olive") else 0.33) * e[4]; cy.height = 5.0
			var n := CollisionShape3D.new(); n.shape = cy; n.position = Vector3(e[0], e[1] + 2.2, e[2]); _solid.add_child(n)
	# low borders where the land simply stops (cliff tops above the sea, city rim, valley rims)
	for w in data["walls"]:
		var yaw: float = w[3] if w.size() > 5 else (0.0 if w[3] == 0 else PI * 0.5)
		_add_box(Transform3D(Basis(Vector3.UP, yaw), Vector3(w[0], w[1], w[2])), Vector3(w[5] if w.size() > 5 else 4.1, w[4] if w.size() <= 5 else 5.0, 0.3))

func _add_box(t: Transform3D, size: Vector3) -> void:
	var b := BoxShape3D.new(); b.size = size
	var n := CollisionShape3D.new(); n.shape = b; n.transform = t; _solid.add_child(n)

# ---------------------------------------------------------------- light and air
func _make_lamps(list: Array) -> void:
	var root := Node3D.new(); root.name = "Lamps"; add_child(root)
	var cols := {w = Color(1.0, 0.70, 0.38), f = Color(1.0, 0.55, 0.22), t = Color(0.30, 0.85, 0.85), v = Color(0.80, 0.45, 1.0), i = Color(0.40, 0.75, 1.0)}
	for d in list:
		var l := OmniLight3D.new(); l.position = Vector3(d[0], d[1], d[2]); l.omni_range = d[4]; l.omni_attenuation = 1.3; l.light_color = cols[d[5]]
		l.distance_fade_enabled = true; l.distance_fade_begin = 48.0; l.distance_fade_length = 16.0; l.light_specular = 0.4; l.light_volumetric_fog_energy = 1.5
		root.add_child(l); _lamps.append([l, float(d[3]) * 1.5, d[5] == "f", float(d[0])])

func _make_environment() -> void:
	_env = Environment.new()
	_sky = ShaderMaterial.new(); _sky.shader = load("res://shaders/world_sky.gdshader"); _sky.set_shader_parameter("noise_tex", load(DIR + "tex/skynoise.res"))
	var sky := Sky.new(); sky.sky_material = _sky; sky.radiance_size = Sky.RADIANCE_SIZE_128; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	_env.background_mode = Environment.BG_SKY; _env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; _env.ambient_light_sky_contribution = 0.72
	_env.tonemap_mode = Environment.TONE_MAPPER_AGX; _env.tonemap_exposure = 1.12; _env.tonemap_white = 6.0
	_env.ssao_enabled = true; _env.ssao_radius = 1.6; _env.ssao_intensity = 2.0; _env.ssao_power = 1.5; _env.ssao_light_affect = 0.12
	_env.glow_enabled = true; _env.glow_bloom = 0.04; _env.glow_hdr_threshold = 1.1; _env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	_env.fog_enabled = true; _env.fog_height = 3.0; _env.fog_height_density = 0.0
	_env.volumetric_fog_enabled = true; _env.volumetric_fog_length = 90.0; _env.volumetric_fog_ambient_inject = 0.35; _env.volumetric_fog_sky_affect = 0.0; _env.volumetric_fog_anisotropy = 0.55
	_env.adjustment_enabled = true; _env.adjustment_contrast = 1.07; _env.adjustment_saturation = 1.1
	var we := WorldEnvironment.new(); we.environment = _env; add_child(we)
	_sun = DirectionalLight3D.new(); _sun.name = "Sun"; _sun.shadow_enabled = true; _sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; _sun.directional_shadow_max_distance = 190.0
	_sun.directional_shadow_split_1 = 0.06; _sun.directional_shadow_split_2 = 0.18; _sun.directional_shadow_split_3 = 0.45; _sun.directional_shadow_blend_splits = true; _sun.shadow_blur = 1.3; _sun.light_angular_distance = 0.0; _sun.shadow_normal_bias = 1.4; _sun.shadow_bias = 0.05
	_sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child(_sun)

# ---------------------------------------------------------------- grass
func _make_grass() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for def in [["grass_clump", 16.0, 820, 2, 0.0, 34.0], ["grass_far", 24.0, 760, 3, 28.0, 74.0]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D
		var ms := _mesh_of(def[0]); if ms.is_empty(): continue
		var m := _shader("grass"); m.set_shader_parameter("r_in", def[4]); m.set_shader_parameter("r_out", def[5])
		mm.mesh = ms[0][1]; mm.instance_count = def[2]
		for i in def[2]:
			var a := rng.randf() * TAU; var s := rng.randf_range(0.8, 1.35)
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a).scaled(Vector3(s, s, s)), Vector3(rng.randf() * def[1], 0, rng.randf() * def[1])))
		var r: int = def[3]
		var cells := []
		for j in range(-r, r + 1):
			for i in range(-r, r + 1):
				var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				add_child(mi); cells.append([mi, i, j])
		_grass.append([def[1], cells])

func _move_grass() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	var p := cam.global_position if cam else _focus
	var q := Vector2(floorf(p.x / 8.0), floorf(p.z / 8.0))
	if q == _last_grass: return
	_last_grass = q
	for g in _grass:
		var s: float = g[0]; var bx := floorf(p.x / s); var bz := floorf(p.z / s)
		for c in g[1]:
			var x: float = (bx + c[1]) * s; var z: float = (bz + c[2]) * s
			var lo := 1e9; var hi := -1e9
			for u in 4:
				for v in 4: var h := terrain_height(x + u * s / 3.0, z + v * s / 3.0); lo = minf(lo, h); hi = maxf(hi, h)
			var mi: MultiMeshInstance3D = c[0]
			mi.position = Vector3(x, 0, z); mi.custom_aabb = AABB(Vector3(-1, lo - 1.5, -1), Vector3(s + 2, hi - lo + 4.0, s + 2)); mi.visible = hi > 2.0

# ---------------------------------------------------------------- particles
func _make_particles() -> void:
	_fx["snow"] = _particles(1700, 6.0, Vector3(24, 9, 24), Vector3(-0.8, -1.7, 0.5), 0.6, 0.045, Color(0.95, 0.97, 1.0, 0.9), 0.0, 0.7)
	_fx["motes"] = _particles(150, 9.0, Vector3(18, 5, 18), Vector3(0.25, 0.05, 0.1), 0.25, 0.022, Color(1.0, 0.84, 0.55, 0.55), 1.2, 0.5)
	_fx["leaves"] = _particles(46, 9.0, Vector3(20, 6, 20), Vector3(0.9, -0.55, 0.4), 0.6, 0.075, Color(0.62, 0.60, 0.26, 1.0), 0.0, 1.2)
	_fx["fireflies"] = _particles(60, 7.0, Vector3(20, 2.2, 20), Vector3(0, 0.05, 0), 0.4, 0.035, Color(0.85, 1.0, 0.35, 1.0), 6.0, 1.6)

func _particles(n: int, life: float, box: Vector3, vel: Vector3, spread: float, size: float, col: Color, glow: float, turb: float) -> GPUParticles3D:
	var g := GPUParticles3D.new(); g.amount = n; g.lifetime = life; g.preprocess = life; g.local_coords = false; g.fixed_fps = 30; g.visibility_aabb = AABB(-box * 1.6, box * 3.2)
	var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = box; p.direction = vel.normalized(); p.spread = 18.0; p.initial_velocity_min = vel.length() * (1.0 - spread * 0.5); p.initial_velocity_max = vel.length() * (1.0 + spread * 0.5); p.gravity = Vector3.ZERO
	p.scale_min = 0.6; p.scale_max = 1.4; p.angular_velocity_min = -120; p.angular_velocity_max = 120; p.angle_max = 360
	p.turbulence_enabled = true; p.turbulence_noise_strength = turb; p.turbulence_noise_scale = 4.0; p.turbulence_influence_min = 0.03; p.turbulence_influence_max = 0.10
	var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.15, 0.8, 1.0]); gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)]); var gt := GradientTexture1D.new(); gt.gradient = gr; p.color_ramp = gt
	g.process_material = p
	var q := QuadMesh.new(); q.size = Vector2(size, size) * 2.0
	var m := StandardMaterial3D.new(); m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.vertex_color_use_as_albedo = true; m.albedo_color = col; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.proximity_fade_enabled = false; m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; m.distance_fade_min_distance = 0.4; m.distance_fade_max_distance = 1.6
	var rad := GradientTexture2D.new(); rad.width = 32; rad.height = 32; rad.fill = GradientTexture2D.FILL_RADIAL; rad.fill_from = Vector2(0.5, 0.5); rad.fill_to = Vector2(1.0, 0.5); var g2 := Gradient.new(); g2.offsets = PackedFloat32Array([0.0, 0.45, 1.0]); g2.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.7), Color(1, 1, 1, 0)]); rad.gradient = g2; m.albedo_texture = rad
	if glow > 0.0: m.emission_enabled = true; m.emission = Color(col.r, col.g, col.b); m.emission_energy_multiplier = glow
	q.material = m; g.draw_pass_1 = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g)
	return g
