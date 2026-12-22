class_name MapBase
extends Node3D
## Everything a map needs: environment and mood, painted materials, kit placement, collision, grass, particles, ink lines.
## A map is a scene with a child of this as root script, Marker3D nodes under Markers, and a data folder with layout.json, height.res, splat.res.

signal player_fell(safe: Vector3)   ## the player dropped into the void and was put back

const DIR := "res://assets/models/world/"
const CELL := 48.0
const CHUNK := 64
const TREES := {olive_0 = "olive_far", olive_1 = "olive_far", olive_2 = "olive_far", cypress_0 = "cypress_far", cypress_1 = "cypress_far", pine_0 = "pine_far", pine_1 = "pine_far", pine_2 = "pine_far", sakura_0 = "sakura_far", sakura_1 = "sakura_far", sakura_2 = "sakura_far"}
const PLANTS := ["bush_a", "bush_b", "bush_pink", "lavender", "poppy", "daisy", "vine_row", "rock_s0", "rock_s1", "rock_m0", "rock_m1", "rock_l0", "ice_0", "ice_1", "dead_tree"]
const NO_SHADOW := ["lavender", "poppy", "daisy", "rock_s0", "rock_s1", "wet_marble", "laundry"]
const LEAVES := {  # sway, highlight, middle, shadow tone, odd-one-out
	olive = [0.05, "b9e27a", "64b35a", "2c7f66", "d5e87c"], broad = [0.05, "b4ee5c", "4fbb4c", "1d8258", "f0e070"], pine = [0.03, "6fd0a0", "2c9478", "175f6c", "8fdc9c"], cypress = [0.022, "7fd068", "2f9a58", "17685a", "a4dc70"],
	sakura = [0.05, "ffdbe8", "ffa3c8", "f07fb2", "ffc8da"], lavender = [0.13, "", "", "", ""], poppy = [0.15, "", "", "", ""], daisy = [0.15, "", "", "", ""]}

## day, gold (low sun), night
const MOODS := {
	zenith = ["0f5bd6", "3b46ad", "080f3a"], middle = ["36a3f6", "d9729f", "173479"], horizon = ["b4ecff", "ffc98a", "4a86c4"],
	c_lit = ["fffffa", "ffe6bc", "9cc0f2"], c_mid = ["cfe4fb", "f7a3a6", "4f72bd"], c_deep = ["8cb0ec", "8f70c6", "2b3f8a"], range_col = ["6ea6ea", "9a74c2", "1f3478"],
	sun = ["fff3d8", "ffb978", "9fbcff"], ambient = ["8a94d4", "9076be", "4c5cae"], sky_amb = ["a8d2ff", "dba6d2", "6484d8"], fog = ["9ad6fb", "f3b1a6", "2c4f96"], water = ["ffffff", "f7b9b4", "5a78c0"]}

var data_dir := DIR
var time_of_day := 15.0
var day_minutes := 0.0      ## real minutes for a whole day, 0 = time stands still
var kind := 0.0             ## map_kind in the shaders
var void_y := -1e9          ## below this the player is carried back to safe ground
var quality := 2
var heights := PackedFloat32Array()
var ox := 0.0
var oz := 0.0
var nx := 0
var nz := 0
var data := {}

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
var _waters: Array = []
var _cloudy: Array = []      # materials that share the tones of the sky's clouds
var _spins: Array = []       # [node, axis, turns per second]
var _post: MeshInstance3D
var _post_mat: ShaderMaterial
var _shaft_mat: ShaderMaterial
var _focus := Vector3(0, 26, 27)
var _w := Vector3.ZERO      # blend weights of the map's zones
var _t := 0.0
var _last_grass := Vector2(1e9, 1e9)
var _dirty := true
var _safe := Vector3.INF
var _safe_t := 0.0

func _ready() -> void:
	_setup()
	data = (load(data_dir + "layout.json") as JSON).data
	ox = data["origin"][0]; oz = data["origin"][1]; nx = int(data["origin"][2]); nz = int(data["origin"][3])
	heights = (load(_tex("height")) as Image).get_data().to_float32_array()
	_decks = data["decks"]
	_make_materials()
	_make_environment()
	_make_ground()
	_place(data)
	_make_colliders(data)
	_make_lamps(data["lights"])
	_make_grass()
	_make_particles()
	_make_post()
	for n in get_node("Markers").get_children():
		if n.is_in_group("portal"): _place_gate(self, (n as Node3D).transform * Transform3D(Basis().scaled(Vector3.ONE * 0.56), Vector3(0, 2.45, 0)))
	_extra()
	var sp := get_node_or_null("Markers/PlayerSpawn") as Node3D
	if sp: _focus = sp.position
	set_quality(int(Game.settings["quality"]))
	set_time_of_day(time_of_day)
	_blend(1.0)

# ---------------------------------------------------------------- what a map overrides
func _setup() -> void: pass                                   ## set data_dir, kind, time_of_day, void_y
func _make_ground() -> void: _make_terrain()
func _extra() -> void: pass
func _zone_weights(_p: Vector3) -> Vector3: return Vector3.ZERO
func _tune(_m: Dictionary) -> void: pass                       ## bend the mood dictionary by _w
func _fx_state(_m: Dictionary, _lamp: float) -> void: pass
func _meadow() -> Dictionary: return {}
func _leaf_tones() -> Dictionary: return {}                     ## other colours for some of LEAVES
func _place_special(_parent: Node3D, _kit: String, _list: Array) -> bool: return false
func zone_at(_p: Vector3) -> String: return ""
func map_name() -> String: return ""

# ---------------------------------------------------------------- public API
func ground_height(x: float, z: float) -> float:
	var y := terrain_height(x, z)
	for d in _decks:
		var dx: float = x - d[0]
		var dz: float = z - d[1]
		if absf(dx) + absf(dz) > (d[2] + d[3]) * 1.42 + 1.0: continue
		var c := cos(d[4]); var s := sin(d[4])
		var u := dx * c - dz * s
		var v := dx * s + dz * c
		if absf(u) <= d[2] and absf(v) <= d[3]:
			var h := lerpf(d[5], d[6], (v + d[3]) / (2.0 * d[3]))
			if d.size() > 7: h += d[7] * (1.0 - pow(v / d[3], 2.0))   # arched bridges
			y = maxf(y, h)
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

func set_time_of_day(h: float) -> void:
	time_of_day = fposmod(h, 24.0)
	_dirty = true

## Call every physics frame with the player position. Cheap when nothing changes.
func update_player(p: Vector3) -> void:
	_focus = p
	if void_y < -1e8: return
	if p.y < void_y:
		var back := _safe if _safe != Vector3.INF else (get_node("Markers/PlayerSpawn") as Node3D).global_position
		player_fell.emit(back)
		if Game.player and Game.player.has_method("warp"): Game.player.warp(back)
		return
	_safe_t += get_physics_process_delta_time()
	if _safe_t > 0.4 and absf(p.y - ground_height(p.x, p.z)) < 0.25:
		_safe_t = 0.0
		for o in [Vector2(1.6, 0), Vector2(-1.6, 0), Vector2(0, 1.6), Vector2(0, -1.6)]:
			if absf(ground_height(p.x + o.x, p.z + o.y) - p.y) > 1.6: return
		_safe = p + Vector3(0, 0.1, 0)

## 0 low, 1 medium, 2 high, 3 ultra
func set_quality(q: int) -> void:
	quality = clampi(q, 0, 3)
	var vp := get_viewport()
	if vp:
		vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_4X][quality]
		vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if quality < 2 else Viewport.SCREEN_SPACE_AA_DISABLED
	RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096, 6144][quality], true)
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM][quality])
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if quality < 2 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	_sun.directional_shadow_max_distance = [70.0, 110.0, 160.0, 220.0][quality]
	_sun.directional_shadow_split_1 = 0.16 if quality < 2 else 0.07
	_env.glow_enabled = quality > 0
	if _post: _post.visible = quality > 0; _post_mat.set_shader_parameter("use_normals", 1.0 if quality > 1 else 0.0)
	for g in _grass:
		var mm: MultiMesh = g[2]
		mm.visible_instance_count = int(mm.instance_count * [0.35, 0.65, 1.0, 1.0][quality])
		(g[3] as ShaderMaterial).set_shader_parameter("r_out", g[4] * [0.6, 0.8, 1.0, 1.25][quality])
		for c in g[1]: (c[0] as Node3D).set_meta("off", quality == 0 and maxi(absi(c[1]), absi(c[2])) > 1)
	_last_grass = Vector2(1e9, 1e9)
	for k in _fx:
		if _fx[k] is GPUParticles3D: (_fx[k] as GPUParticles3D).amount_ratio = [0.35, 0.65, 1.0, 1.0][quality]
	if _fx.has("shafts"): (_fx["shafts"] as Node3D).visible = quality > 0
	for l in _lamps: (l[0] as OmniLight3D).distance_fade_begin = [22.0, 34.0, 48.0, 70.0][quality]

# ---------------------------------------------------------------- per frame
func _process(dt: float) -> void:
	_t += dt
	if day_minutes > 0.0:
		time_of_day = fposmod(time_of_day + dt * 24.0 / (day_minutes * 60.0), 24.0)
		if Engine.get_process_frames() % 6 == 0: _dirty = true
	for r in _rings:
		var n: Node3D = r[0]
		n.rotation = r[1] + r[2] * _t
		n.position.y = r[3] + sin(_t * 0.9 + r[4]) * 0.10
	for s in _spins: (s[0] as Node3D).rotate_object_local(s[1], TAU * s[2] * dt)
	_blend(1.0 - exp(-dt * 1.4))
	for k in _fx: (_fx[k] as Node3D).global_position = _focus + Vector3(0, 9.0 if k == "snow" else (0.0 if k == "shafts" else 3.0), 0)
	_move_grass()
	for l in _lamps:
		if l[2]: (l[0] as OmniLight3D).light_energy = l[1] * _lamp_power() * (0.85 + 0.15 * sin(_t * 9.0 + l[3]) * sin(_t * 5.7 + l[3] * 2.0))

func _lamp_power() -> float:
	return lerpf(0.12, 1.0, smoothstep(17.2, 18.8, time_of_day) if time_of_day > 12.0 else 1.0 - smoothstep(5.2, 6.8, time_of_day))

func _blend(k: float) -> void:
	var target := _zone_weights(_focus)
	if not _dirty and _w.distance_squared_to(target) < 1e-6: return
	_w = target if _dirty and k >= 1.0 else _w.lerp(target, k)
	_dirty = false
	var t := (time_of_day - 6.0) / 12.0 * PI
	var up := sin(t)
	var night := 1.0 - smoothstep(-0.20, -0.02, up); var day := smoothstep(0.22, 0.52, up); var gold := clampf(1.0 - night - day, 0.0, 1.0)
	var elev := pow(maxf(up, 0.0), 0.55)
	var m := {night = night, sun_energy = 1.06 * day + 1.08 * gold + 0.46 * night, fog_begin = 45.0, fog_end = 900.0, fog_max = 0.80, fog_curve = 0.85, overcast = 0.0, ranges = 1.0, eclipse = 0.0, cloud_alpha = 1.0, aurora = 0.0, glow = 0.55, sat = 1.05, water_glitter = 1.0 - night * 0.5, shafts = 0.10 * day + 0.16 * gold + 0.03 * night}
	m.sun_dir = Vector3(cos(t) * 0.80, maxf(elev, 0.10), 0.66).normalized()
	m.moon_dir = Vector3(-0.42, 0.40, -0.62).normalized()
	m.light_dir = m.sun_dir if up > -0.06 else Vector3(-0.45, 0.80, 0.42).normalized()
	for key in MOODS: m[key] = _mix3(MOODS[key], day, gold, night)
	_tune(m)
	_sun.basis = Basis.looking_at(-(m.light_dir as Vector3), Vector3.UP)
	_sun.light_color = m.sun; _sun.light_energy = m.sun_energy
	RenderingServer.global_shader_parameter_set("toon_ambient", m.ambient)
	RenderingServer.global_shader_parameter_set("toon_sky", m.sky_amb)
	for p in ["zenith", "middle", "horizon", "c_lit", "c_mid", "c_deep", "range_col", "sun_dir", "moon_dir", "night", "overcast", "ranges", "eclipse", "cloud_alpha", "aurora"]: _sky.set_shader_parameter(p, m[p])
	_sky.set_shader_parameter("sun_col", m.sun)
	_env.ambient_light_color = m.ambient; _env.ambient_light_energy = 0.75
	_env.fog_light_color = m.fog; _env.fog_density = m.fog_max; _env.fog_depth_begin = m.fog_begin; _env.fog_depth_end = m.fog_end; _env.fog_depth_curve = m.fog_curve
	_env.glow_intensity = m.glow; _env.adjustment_saturation = m.sat
	for w in _waters:
		var wl: Color = (m.water as Color).srgb_to_linear()
		w.set_shader_parameter("tint", Vector3(wl.r, wl.g, wl.b)); w.set_shader_parameter("horizon", (m.horizon as Color).lerp(m.middle, 0.25)); w.set_shader_parameter("sun_dir", m.light_dir if night < 0.5 else m.moon_dir); w.set_shader_parameter("sun_col", m.sun); w.set_shader_parameter("glitter", m.water_glitter)
	for cm: ShaderMaterial in _cloudy:
		for p in ["c_lit", "c_mid", "c_deep", "horizon", "light_dir"]: cm.set_shader_parameter(p, m[p])
	var lp := _lamp_power()
	for n in ["Glow", "Terrain", "Solid"]:
		if _mats.has(n): (_mats[n] as ShaderMaterial).set_shader_parameter("lamp", lp)
	for l in _lamps:
		if not l[2]: (l[0] as OmniLight3D).light_energy = l[1] * lp
	var pb := lerpf(1.0, 0.55, night)
	for k2 in _fx:
		if _fx[k2].has_meta("pm"): (_fx[k2].get_meta("pm") as ShaderMaterial).set_shader_parameter("bright", pb)
	if _fx.has("shafts"):
		var ld: Vector3 = m.light_dir; var cam_side := ld.cross(Vector3.UP).normalized()
		(_fx["shafts"] as Node3D).basis = Basis(cam_side, ld, cam_side.cross(ld)); _shaft_mat.set_shader_parameter("power", m.shafts); _shaft_mat.set_shader_parameter("col", m.sun)
	_fx_state(m, lp)

func _mix3(c: Array, day: float, gold: float, night: float) -> Color:
	var a := Color(c[0]); var b := Color(c[1]); var d := Color(c[2])
	return Color(a.r * day + b.r * gold + d.r * night, a.g * day + b.g * gold + d.g * night, a.b * day + b.b * gold + d.b * night)

func _emit(n: String, on: bool) -> void:
	if _fx.has(n) and (_fx[n] as GPUParticles3D).emitting != on: (_fx[n] as GPUParticles3D).emitting = on

# ---------------------------------------------------------------- materials
func _tex(n: String) -> String: return data_dir + ("tex/" if data_dir == DIR else "") + n + ".res"

func _shader(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_%s.gdshader" % n)
	for u in m.shader.get_shader_uniform_list():
		match String(u["name"]):
			"tex_alb": m.set_shader_parameter("tex_alb", _mats["_alb"])
			"height_map": m.set_shader_parameter("height_map", _mats["_height"])
			"splat_map": m.set_shader_parameter("splat_map", _mats["_splat"])
			"normal_map":
				if _mats.has("_tnormal"): m.set_shader_parameter("normal_map", _mats["_tnormal"])
			"map_kind": m.set_shader_parameter("map_kind", kind)
			"origin": m.set_shader_parameter("origin", Vector2(ox, oz))
			"msize": m.set_shader_parameter("msize", Vector2(nx, nz))
			"grass_a", "grass_b", "grass_c", "grass_d":
				if _meadow().has(u["name"]): m.set_shader_parameter(u["name"], _meadow()[u["name"]])
	return m

func _make_materials() -> void:
	_mats["_alb"] = load(DIR + "tex/alb.res")
	_mats["_height"] = ImageTexture.create_from_image(load(_tex("height")) as Image)
	_mats["_splat"] = load(_tex("splat"))
	if ResourceLoader.exists(_tex("tnormal")): _mats["_tnormal"] = load(_tex("tnormal"))
	for n in ["Solid", "Cloth", "Glow", "Ice", "Fall", "Portal", "Cloud", "Terrain"]: _mats[n] = _shader(n.to_lower())
	if not _mats.has("_tnormal"): (_mats["Terrain"] as ShaderMaterial).set_shader_parameter("use_mesh", 1.0)
	if data.has("arena"):
		var ar: Array = data["arena"]; (_mats["Terrain"] as ShaderMaterial).set_shader_parameter("arena", Vector4(ar[0], ar[1], ar[2], ar[3]))
	_cloudy.append(_mats["Cloud"])
	for l: String in LEAVES:
		var def: Array = _leaf_tones().get(l, LEAVES[l])
		var m := _shader("foliage"); m.set_shader_parameter("leaf", load(DIR + "tex/leaf_%s.res" % l)); m.set_shader_parameter("sway", def[0]); m.set_shader_parameter("snowy", 1.0 if l == "pine" else 0.6)
		_mats["Leaf_" + l] = m
		if def[1] == "": m.set_shader_parameter("own_colour", 1.0); continue
		m.set_shader_parameter("hi", Color(def[1])); m.set_shader_parameter("mid", Color(def[2])); m.set_shader_parameter("lo", Color(def[3])); m.set_shader_parameter("alt", Color(def[4]))
		var h := m.duplicate() as ShaderMaterial; h.set_shader_parameter("solid", 1.0); _mats["Heart_" + l] = h
	var w := _shader("water"); w.set_shader_parameter("wave", 0.0); w.set_shader_parameter("scale", 0.35); w.set_shader_parameter("foam_w", 0.12); w.set_shader_parameter("clear_m", 1.6)
	_mats["Water"] = w; _waters.append(w)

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

## A river ribbon through pts [[x,y,z],...]
func _ribbon(pts: Array, half: float, mat: Material) -> MeshInstance3D:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in pts.size():
		var a: Array = pts[maxi(i - 1, 0)]; var b: Array = pts[mini(i + 1, pts.size() - 1)]
		var t := Vector3(b[0] - a[0], 0, b[2] - a[2]).normalized(); var n := Vector3(-t.z, 0, t.x) * half
		var c := Vector3(pts[i][0], pts[i][1], pts[i][2])
		for s in [-1.0, 1.0]:
			st.set_normal(Vector3.UP); st.set_color(Color(0.55, 0.78, 0.90)); st.set_uv(Vector2(s, i * 0.5)); st.add_vertex(c + n * s)
		if i > 0:
			var q := i * 2
			for x in [q - 2, q, q - 1, q - 1, q, q + 1]: st.add_index(x)
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.material_override = mat; add_child(mi)
	return mi

## A waterfall leaving lip in direction yaw, falling `drop` metres. fade: dissolves into mist before the end.
func _waterfall(lip: Vector3, yaw: float, width: float, drop: float, out := 6.0, fade := false) -> MeshInstance3D:
	var fs := SurfaceTool.new(); fs.begin(Mesh.PRIMITIVE_TRIANGLES); var d := Vector3(sin(yaw), 0, cos(yaw)); var s := Vector3(cos(yaw), 0, -sin(yaw)); var n := 14; var m := 6
	for i in n + 1:
		var v := i / float(n); var fall := drop * v * v; var fwd := out * sqrt(v)
		for j in m + 1:
			var u := (j / float(m) - 0.5) * 2.0; var bulge := (1.0 - u * u) * 0.10 * width
			fs.set_normal((d + Vector3(0, 0.3, 0)).normalized()); fs.set_uv(Vector2(u * width * 0.5, (fall + fwd * 0.6) / 4.0)); fs.add_vertex(lip + d * (fwd + bulge * v) + s * u * width * 0.5 * (1.0 - 0.10 * v) + Vector3(0, 0.05 - fall, 0))
		if i > 0:
			for j in m:
				var q := i * (m + 1) + j; var p := q - m - 1
				for x in [p, p + 1, q, p + 1, q + 1, q]: fs.add_index(x)
	var fm := MeshInstance3D.new(); fm.mesh = fs.commit(); fm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(fm)
	var mat := _shader("fall"); mat.set_shader_parameter("fade_end", (drop + out * 0.6) / 4.0 if fade else 0.0); fm.material_override = mat
	return fm

# ---------------------------------------------------------------- placement
func _xf(e: Array) -> Transform3D:
	var b := Basis(Vector3.UP, e[3])
	if e.size() > 6: b = b * Basis(Vector3.RIGHT, e[6])
	return Transform3D(b.scaled_local(Vector3(e[4] * (e[5] if e.size() > 5 else 1.0), e[4], e[4])), Vector3(e[0], e[1], e[2]))

func _place(d: Dictionary) -> void:
	var arch := Node3D.new(); arch.name = "Architecture"; add_child(arch)
	var nat := Node3D.new(); nat.name = "Nature"; add_child(nat)
	var cells := {}
	for kit: String in d["kits"]:
		var list: Array = d["kits"][kit]
		if kit == "aetherstone":
			for e in list: _place_stone(arch, e)
			continue
		if _place_special(arch, kit, list): continue
		if TREES.has(kit) or kit in PLANTS or list.size() >= 3:
			for e in list:
				var key := Vector2i(floori(e[0] / CELL), floori(e[2] / CELL)); var x := _xf(e)
				_cell(cells, kit, key).append(x)
				if TREES.has(kit): _cell(cells, TREES[kit], key).append(x)
			continue
		for e in list:
			var x := _xf(e)
			for m in _mesh_of(kit):
				var mi := MeshInstance3D.new(); mi.mesh = m[1]; mi.transform = x
				var size := (m[1] as Mesh).get_aabb().size.length() * float(e[4])
				if size < 14.0: mi.visibility_range_end = clampf(size * 48.0, 70.0, 420.0); mi.visibility_range_end_margin = 4.0
				if kit in NO_SHADOW: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				arch.add_child(mi)
	var far_kits := TREES.values()
	for kit: String in cells:
		var natural: bool = TREES.has(kit) or kit in PLANTS or kit in far_kits
		for m in _mesh_of(kit):
			var diag := (m[1] as Mesh).get_aabb().size.length()
			for key: Vector2i in cells[kit]:
				var xs: Array = cells[kit][key]
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = m[1]; mm.instance_count = xs.size()
				var c := Vector3((key.x + 0.5) * CELL, 0, (key.y + 0.5) * CELL); c.y = (xs[0] as Transform3D).origin.y
				for i in xs.size(): mm.set_instance_transform(i, Transform3D(xs[i].basis, xs[i].origin - c))
				var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = c; (nat if natural else arch).add_child(mi)
				if kit in far_kits: mi.visibility_range_begin = 78.0
				elif TREES.has(kit): mi.visibility_range_end = 78.0
				elif kit in ["lavender", "poppy", "daisy", "rock_s0", "rock_s1"]: mi.visibility_range_end = 100.0
				elif kit in ["bush_a", "bush_b", "bush_pink", "vine_row"]: mi.visibility_range_end = 190.0
				elif not natural and diag < 14.0: mi.visibility_range_end = clampf(diag * 48.0, 70.0, 420.0) + 34.0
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

## A sky gate: frame, turning disc of sky, a ring of stones drifting round it.
func _place_gate(parent: Node3D, x: Transform3D) -> void:
	var root := Node3D.new(); root.transform = x; parent.add_child(root)
	for m in _mesh_of("sky_gate"):
		var mi := MeshInstance3D.new(); mi.mesh = m[1]; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(mi)
		if m[0] == "outer": _rings.append([mi, Vector3.ZERO, Vector3(0, 0, 0.12), 0.0, 1.0])

## An additive cone of light along +Z of the returned node.
func _light_cone(length: float, r0: float, r1: float, power: float) -> MeshInstance3D:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 24
	for i in n + 1:
		var a := TAU * i / n; var d := Vector3(cos(a), sin(a), 0)
		for e in [[r0, 0.0], [r1, 1.0]]: st.set_normal(d); st.set_uv(Vector2(float(i) / n, e[1])); st.add_vertex(d * e[0] + Vector3(0, 0, length * e[1]))
		if i > 0:
			var q := i * 2
			for k in [q - 2, q - 1, q, q - 1, q + 1, q]: st.add_index(k)
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_beam.gdshader"); m.set_shader_parameter("power", power); mi.material_override = m
	return mi

# ---------------------------------------------------------------- collision
func _make_colliders(d: Dictionary) -> void:
	_solid = StaticBody3D.new(); _solid.name = "Solid"; _solid.collision_layer = 1; _solid.collision_mask = 0; add_child(_solid)
	var cols: Dictionary = d["colliders"]
	for kit: String in cols:
		for e in d["kits"][kit]:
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
		for e in d["kits"].get(kit, []):
			if absf(e[0]) > 178.0: continue
			var cy := CylinderShape3D.new(); cy.radius = (0.38 if kit.begins_with("olive") or kit.begins_with("sakura") else 0.33) * e[4]; cy.height = 5.0
			var n := CollisionShape3D.new(); n.shape = cy; n.position = Vector3(e[0], e[1] + 2.2, e[2]); _solid.add_child(n)
	for b in d.get("bridges", []): _bridge_body(b)
	# low borders where the land simply stops (cliff tops above the sea, city rim, valley rims)
	for w in d["walls"]:
		var yaw: float = w[3] if w.size() > 5 else (0.0 if w[3] == 0 else PI * 0.5)
		_add_box(Transform3D(Basis(Vector3.UP, yaw), Vector3(w[0], w[1] + 3.5, w[2])), Vector3(w[5] if w.size() > 5 else 4.1, (w[4] if w.size() <= 5 else 5.0) + 7.0, 0.3))   # tall enough for a double jump

## One smooth walkable strip for an arched bridge [x0,z0,y0,x1,z1,y1,width,arch], plus railings.
func _bridge_body(b: Array) -> void:
	var p0 := Vector3(b[0], b[2], b[1]); var p1 := Vector3(b[3], b[5], b[4]); var flat := Vector3(p1.x - p0.x, 0, p1.z - p0.z); var ln := flat.length(); var side := flat.normalized().cross(Vector3.UP) * float(b[6]) * 0.5; var n := maxi(6, int(ln / 1.5)); var pts: Array[Vector3] = []; var f := PackedVector3Array()
	var land := (float(b[8]) if b.size() > 8 else 0.4) + 0.3
	pts.append(p0 - flat.normalized() * land)
	for i in n + 1:
		var t := i / float(n)
		pts.append(p0 + flat * t + Vector3(0, (p1.y - p0.y) * t + float(b[7]) * (1.0 - pow(2.0 * t - 1.0, 2.0)), 0))
	pts.append(Vector3(p1.x, p1.y, p1.z) + flat.normalized() * land); n += 2
	for i in n:
		var a := pts[i]; var c := pts[i + 1]
		for t in [[a - side, a + side, c + side], [a - side, c + side, c - side]]: f.append_array(PackedVector3Array(t))
		for sg: float in [-1.0, 1.0]:   # rails
			var m := (a + c) * 0.5 + side * sg * 1.03; var d := c - a; _add_box(Transform3D(Basis.looking_at(d.normalized(), Vector3.UP), m + Vector3(0, 0.5, 0)), Vector3(0.3, 1.5, d.length() + 0.1))
	var sh := ConcavePolygonShape3D.new(); sh.backface_collision = true; sh.set_faces(f); var cs := CollisionShape3D.new(); cs.shape = sh; _solid.add_child(cs)

## Instances a kit that has a turning part called `spin`. pivot in kit space, axis = the way it faces (+Z).
func _place_spinner(parent: Node3D, kit: String, e: Array, pivot: Vector3, turns: float) -> void:
	var root := Node3D.new(); root.transform = _xf(e); parent.add_child(root)
	for m in _mesh_of(kit):
		var mi := MeshInstance3D.new(); mi.mesh = m[1]; root.add_child(mi)
		if m[0] == "spin": mi.position = pivot; _spins.append([mi, Vector3(0, 0, 1), turns])

func _add_box(t: Transform3D, size: Vector3) -> void:
	var b := BoxShape3D.new(); b.size = size
	var n := CollisionShape3D.new(); n.shape = b; n.transform = t; _solid.add_child(n)

# ---------------------------------------------------------------- light and air
func _make_lamps(list: Array) -> void:
	var root := Node3D.new(); root.name = "Lamps"; add_child(root)
	var cols := {w = Color("ffc070"), f = Color("ff9a48"), t = Color("5fe8f0"), v = Color("d080ff"), i = Color("78c8ff"), p = Color("ff90c8")}
	for d in list:
		var l := OmniLight3D.new(); l.position = Vector3(d[0], d[1], d[2]); l.omni_range = d[4]; l.omni_attenuation = 1.0; l.light_color = cols[d[5]]
		l.distance_fade_enabled = true; l.distance_fade_begin = 48.0; l.distance_fade_length = 16.0; l.light_specular = 0.0
		root.add_child(l); _lamps.append([l, float(d[3]) * 0.62, d[5] == "f", float(d[0])])

func _make_environment() -> void:
	_env = Environment.new()
	_sky = ShaderMaterial.new(); _sky.shader = load("res://shaders/world_sky.gdshader")
	for p in [["noise_tex", "skynoise"], ["near_tex", "clouds_near"], ["far_tex", "clouds_far"]]: _sky.set_shader_parameter(p[0], load(DIR + "tex/%s.res" % p[1]))
	var sky := Sky.new(); sky.sky_material = _sky; sky.radiance_size = Sky.RADIANCE_SIZE_32; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	_env.background_mode = Environment.BG_SKY; _env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; _env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; _env.tonemap_exposure = 1.0
	_env.glow_enabled = true; _env.glow_bloom = 0.0; _env.glow_hdr_threshold = 1.0; _env.glow_hdr_scale = 1.6; _env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	_env.fog_enabled = true; _env.fog_mode = Environment.FOG_MODE_DEPTH; _env.fog_sky_affect = 0.0; _env.fog_aerial_perspective = 0.0; _env.fog_sun_scatter = 0.0
	_env.adjustment_enabled = true; _env.adjustment_contrast = 1.02; _env.adjustment_saturation = 1.05
	var we := WorldEnvironment.new(); we.environment = _env; add_child(we)
	_sun = DirectionalLight3D.new(); _sun.name = "Sun"; _sun.shadow_enabled = true; _sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; _sun.directional_shadow_max_distance = 160.0
	_sun.directional_shadow_split_1 = 0.07; _sun.directional_shadow_split_2 = 0.20; _sun.directional_shadow_split_3 = 0.48; _sun.directional_shadow_blend_splits = true; _sun.shadow_blur = 0.8; _sun.light_angular_distance = 0.0; _sun.shadow_normal_bias = 1.4; _sun.shadow_bias = 0.05
	_sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child(_sun)

func _make_post() -> void:
	_post = MeshInstance3D.new(); _post.name = "Ink"; var q := QuadMesh.new(); q.size = Vector2.ONE; _post.mesh = q
	_post_mat = ShaderMaterial.new(); _post_mat.shader = load("res://shaders/post_outline.gdshader"); _post_mat.render_priority = -100   # before grass, petals and water, after everything solid
	_post.material_override = _post_mat; _post.extra_cull_margin = 16384.0; _post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _post.ignore_occlusion_culling = true; add_child(_post)

# ---------------------------------------------------------------- grass
func _make_grass() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for def in [["grass_clump", 16.0, 1150, 2, 0.0, 34.0], ["grass_far", 24.0, 1050, 3, 27.0, 78.0]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D
		var ms := _mesh_of(def[0]); if ms.is_empty(): continue
		var m := _shader("grass"); m.render_priority = -99; m.set_shader_parameter("r_in", def[4]); m.set_shader_parameter("r_out", def[5])
		mm.mesh = ms[0][1]; mm.instance_count = def[2]
		for i in def[2]:
			var a := rng.randf() * TAU; var s := rng.randf_range(0.85, 1.35)
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a).scaled(Vector3(s, s, s)), Vector3(rng.randf() * def[1], 0, rng.randf() * def[1])))
		var r: int = def[3]
		var cells := []
		for j in range(-r, r + 1):
			for i in range(-r, r + 1):
				var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
				add_child(mi); cells.append([mi, i, j])
		_grass.append([def[1], cells, mm, m, def[5]])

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
			for u in 5:
				for v in 5:
					var h := terrain_height(x + u * s / 4.0, z + v * s / 4.0)
					if h > void_y: lo = minf(lo, h); hi = maxf(hi, h)
			var mi: MultiMeshInstance3D = c[0]
			var on: bool = hi > (2.0 if void_y < -1e8 else void_y) and not mi.get_meta("off", false)
			mi.visible = on
			if on: mi.position = Vector3(x, 0, z); mi.custom_aabb = AABB(Vector3(-1, lo - 1.5, -1), Vector3(s + 2, hi - lo + 4.0, s + 2))

# ---------------------------------------------------------------- particles
func _make_particles() -> void:
	_fx["motes"] = _particles(90, 9.0, Vector3(18, 5, 18), Vector3(0.25, 0.05, 0.1), 0.25, 0.018, [Color("fff3c0")], 0.5)
	_make_wind()
	_make_shafts()

## small bent cards, each in one of several flat colours
func _particles(n: int, life: float, box: Vector3, vel: Vector3, spread: float, size: float, cols: Array, turb: float, spin := 180.0) -> GPUParticles3D:
	var g := GPUParticles3D.new(); g.amount = n; g.lifetime = life; g.preprocess = life; g.local_coords = false; g.fixed_fps = 30; g.visibility_aabb = AABB(-box * 1.6, box * 3.2)
	var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = box; p.direction = vel.normalized(); p.spread = 18.0; p.initial_velocity_min = vel.length() * (1.0 - spread * 0.5); p.initial_velocity_max = vel.length() * (1.0 + spread * 0.5); p.gravity = Vector3.ZERO
	p.scale_min = 0.65; p.scale_max = 1.35; p.angular_velocity_min = -spin; p.angular_velocity_max = spin; p.angle_min = -180; p.angle_max = 180; p.set_particle_flag(ParticleProcessMaterial.PARTICLE_FLAG_ROTATE_Y, true)
	p.turbulence_enabled = true; p.turbulence_noise_strength = turb; p.turbulence_noise_scale = 4.0; p.turbulence_influence_min = 0.03; p.turbulence_influence_max = 0.10
	var gi := Gradient.new(); var of := PackedFloat32Array(); var cs := PackedColorArray()
	for i in cols.size(): of.append(float(i) / cols.size()); cs.append(cols[i])
	gi.offsets = of; gi.colors = cs; gi.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT; var g1 := GradientTexture1D.new(); g1.gradient = gi; p.color_initial_ramp = g1
	var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.1, 0.9, 1.0]); gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)]); var gt := GradientTexture1D.new(); gt.gradient = gr; p.color_ramp = gt
	g.process_material = p
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for t: Vector3 in [Vector3(0, -1, 0), Vector3(0.62, 0.1, 0.35), Vector3(0, 0.75, 0), Vector3(0, -1, 0), Vector3(0, 0.75, 0), Vector3(-0.62, 0.1, 0.35)]: st.add_vertex(t * size)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_petal.gdshader"); st.set_material(m); g.set_meta("pm", m)
	g.draw_pass_1 = st.commit(); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g)
	return g

func _make_wind() -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 40
	for i in n + 1:
		var u := i / float(n); var p := Vector3((u - 0.5) * 11.0, sin(u * 7.0) * 0.35, sin(u * 4.0) * 0.8)
		if u > 0.55:
			var a := (u - 0.55) / 0.45 * TAU * 0.95
			p = Vector3(0.55 + sin(a) * 0.9 + (u - 0.55) * 3.0, sin(0.55 * 7.0) * 0.35 + 0.9 - cos(a) * 0.9, sin(2.2) * 0.8 + (u - 0.55) * 1.5)
		for s in [0.0, 1.0]: st.set_uv(Vector2(u, s)); st.add_vertex(p + Vector3(0, (s - 0.5) * 0.075, 0))
		if i > 0:
			var q := i * 2
			for x in [q - 2, q, q - 1, q - 1, q, q + 1]: st.add_index(x)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = st.commit(); mm.instance_count = 7
	for i in 7:
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, -0.42 + (i % 3 - 1) * 0.12), Vector3(sin(i * 2.4) * (8.0 + i * 1.6), 0.5 + (i % 3) * 1.3, cos(i * 2.4) * (8.0 + i * 1.6)))); mm.set_instance_custom_data(i, Color(i * 0.143, 0, 0))
	_fx["wind"] = _fx_cards(mm, "wind", AABB(Vector3(-40, -10, -40), Vector3(80, 30, 80)))

func _make_shafts() -> void:
	var q := QuadMesh.new(); q.size = Vector2(1, 1); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = 14
	for i in 14:
		var a := i * 2.4; var r := 7.0 + i * 1.5; var w := 1.2 + (i * 7 % 5) * 0.55
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a * 1.7).scaled_local(Vector3(w, 26.0, 1.0)), Vector3(sin(a) * r, 9.0, cos(a) * r))); mm.set_instance_custom_data(i, Color(fmod(i * 0.37, 1.0), 0, 0))
	var mi := _fx_cards(mm, "shaft", AABB(Vector3(-45, -30, -45), Vector3(90, 70, 90))); _shaft_mat = mi.material_override; _fx["shafts"] = mi

func _fx_cards(mm: MultiMesh, shader: String, box: AABB) -> MultiMeshInstance3D:
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_%s.gdshader" % shader); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = box; add_child(mi)
	return mi
