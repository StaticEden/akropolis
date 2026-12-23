class_name MapBase
extends Node3D
## Everything a map needs: sky and weather, scanned materials, kit placement, collision, grass, particles, reflections.
## A map is a scene with a child of this as root script, Marker3D nodes under Markers, and a data folder with layout.json, height.res, splat.res.

signal player_fell(safe: Vector3)   ## the player dropped into the void and was put back
signal weather_changed(kind: String)
signal lightning(strength: float)   ## a flash just happened, thunder should follow

const DIR := "res://assets/models/world/"
const PBR := "res://assets/textures/pbr/"
const CELL := 48.0
const CHUNK := 64
const TREES := {olive_0 = "olive_far", olive_1 = "olive_far", olive_2 = "olive_far", cypress_0 = "cypress_far", cypress_1 = "cypress_far", pine_0 = "pine_far", pine_1 = "pine_far", pine_2 = "pine_far", plane_0 = "plane_far", plane_1 = "plane_far", plane_2 = "plane_far", maple_0 = "maple_far", maple_1 = "maple_far", maple_2 = "maple_far", ash_0 = "ash_far", palm_0 = "palm_far", palm_1 = "palm_far", palm_2 = "palm_far", ghost_0 = "ghost_far", ghost_1 = "ghost_far", ghost_2 = "ghost_far"}
const TRUNK := {olive = 0.55, plane = 0.50, maple = 0.50, ghost = 0.50, ash = 0.30, palm = 0.28, pine = 0.33, cypress = 0.38}
const PLANTS := ["bush_a", "bush_b", "bush_autumn", "bush_ghost", "lavender", "poppy", "daisy", "heather", "wild", "fern_0", "fern_1", "palm_young", "vine_row", "rock_s0", "rock_s1", "rock_m0", "rock_m1", "rock_l0", "rock_l1", "rock_flat", "rock_gold", "pebbles", "stump", "trunk", "ice_0", "ice_1", "dead_tree"]
const SMALL := ["lavender", "poppy", "daisy", "heather", "wild", "fern_0", "fern_1", "rock_s0", "rock_s1", "pebbles"]
const NO_SHADOW := ["lavender", "poppy", "daisy", "heather", "wild", "fern_0", "fern_1", "pebbles", "wet_marble", "laundry"]
## one kit built from others, or a kit with other leaves
const JOINED := {lamp_post = [["lamp_iron"], ["lamp_glass"]],   # kit, x, y, z, yaw, scale
	king = [["plinth"], ["st_king", 0.0, 1.86, 0.0, 0.0, 1.55]], knight = [["plinth"], ["st_horse", 0.0, 1.86, 0.0, 0.8, 1.30]], lion = [["plinth"], ["st_lion", 0.0, 1.86, 0.0, 0.0, 1.55]],
	crates_a = [["chest_wide", 0.0, 0.0, 0.0, 0.1, 1.15], ["chest_long", 0.95, 0.0, -0.15, 1.35, 1.5], ["chest_long", 0.05, 0.60, 0.0, 0.35, 1.35], ["basket", -0.80, 0.0, 0.25, 0.4, 1.35], ["basket", -0.72, 0.0, -0.42, 1.9, 1.1], ["vase_blue", 0.95, 0.49, -0.15, 0.0, 0.6]],
	crates_b = [["barrel", 0.0, 0.0, 0.0, 0.0, 1.15], ["barrel", 0.92, 0.0, -0.1, 2.0, 1.15], ["barrel", 0.45, 1.0, 0.03, 1.0, 1.05], ["chest_wide", -0.95, 0.0, 0.0, 0.25, 1.1], ["basket", -0.95, 0.50, 0.0, 0.8, 1.2]]}
const REDRESS := {maple_0 = ["plane_0", "Leaf_plane", "Leaf_maple"], maple_1 = ["plane_1", "Leaf_plane", "Leaf_maple"], maple_2 = ["plane_2", "Leaf_plane", "Leaf_maple"], maple_far = ["plane_far", "Leaf_plane", "Leaf_maple"], ghost_0 = ["plane_0", "Leaf_plane", "Leaf_ghost"], ghost_1 = ["plane_1", "Leaf_plane", "Leaf_ghost"], ghost_2 = ["plane_2", "Leaf_plane", "Leaf_ghost"], ghost_far = ["plane_far", "Leaf_plane", "Leaf_ghost"], bush_ghost = ["bush_autumn", "Leaf_autumn", "Leaf_ghost2"]}
const LEAVES := {  # picture, sway, snow, two tints, gain
	olive = ["olive", 0.045, 0.5, "e8ecd8", "c9cfa8", 1.15], plane = ["broad", 0.05, 0.4, "d2dcae", "d8d49a", 0.80], maple = ["broad", 0.05, 0.4, "ffa040", "e0561e", 1.45], ash = ["broad", 0.05, 0.4, "ffffff", "d8dca8", 1.0], broad = ["broad", 0.03, 0.4, "e8f0d0", "c0c890", 0.95], ivy = ["broad", 0.02, 0.4, "b8c898", "8c9c70", 0.80],
	bush = ["bush", 0.04, 0.5, "ffffff", "d8d0a0", 1.15], autumn = ["bush", 0.05, 0.5, "ff9a3c", "d85a20", 1.75], shrub = ["shrub", 0.03, 0.4, "e0e8d8", "b8c8a0", 0.95], pine = ["pine", 0.025, 0.55, "b8c8b0", "90a890", 0.85], cypress = ["cypress", 0.018, 0.35, "c0d0a8", "98a880", 0.95], palm = ["palm", 0.05, 0.0, "ffffff", "e8d890", 1.15], grass = ["grass", 0.10, 0.4, "8f9a58", "b0a060", 0.75], fern = ["fern", 0.06, 0.3, "ffffff", "c8b870", 1.0],
	ghost = ["broad", 0.05, 0.0, "b0a8d8", "7868b0", 0.55], ghost2 = ["bush", 0.05, 0.0, "a898d0", "6858a0", 0.60], lavender = ["lavender", 0.13, 0.0, "ffffff", "d8d0e8", 1.0], poppy = ["poppy", 0.15, 0.0, "ffffff", "ffe0d0", 1.0], daisy = ["daisy", 0.15, 0.0, "ffffff", "f0f0e0", 1.0], heather = ["heather", 0.10, 0.2, "ffffff", "d8c0c8", 1.0], wild = ["wild", 0.15, 0.0, "ffffff", "f0e8c0", 1.0]}

## clear day, low sun, night
const MOODS := {
	sun = ["fff2df", "ffb673", "a9c0ee"], fog = ["b4c8da", "d9b08e", "1a2740"], bounce = ["a99c86", "a98468", "2c3a58"], haze = ["c3d4e2", "e8c09a", "243453"]}
## overcast, darkness, fog, rain, snow, wind, wetness
const WEATHER := {clear = [0.0, 0.0, 0.0, 0.0, 0.0, 0.22, 0.0], fair = [0.0, 0.0, 0.05, 0.0, 0.0, 0.34, 0.0], overcast = [1.0, 0.0, 0.25, 0.0, 0.0, 0.42, 0.0], fog = [0.85, 0.0, 1.0, 0.0, 0.0, 0.12, 0.25], rain = [1.0, 0.45, 0.55, 0.65, 0.0, 0.52, 1.0], storm = [1.0, 1.0, 0.60, 1.0, 0.0, 0.95, 1.0], snow = [1.0, 0.0, 0.60, 0.0, 1.0, 0.45, 0.05]}
const SKY_SUN := {clear = [0.600, 1.75], fair = [0.595, 1.85], gold = [0.610, 0.95], overcast = [0.596, 0.62], storm = [0.288, 0.80], night = [0.600, 0.16]}   # where the photographed sun stands (turns), gain

var data_dir := DIR
var time_of_day := 15.0
var day_minutes := 0.0      ## real minutes for a whole day, 0 = time stands still
var auto_weather := true    ## change the weather gently by itself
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
var _spins: Array = []       # [node, axis, turns per second]
var _probes: Array = []
var _shaft_mat: ShaderMaterial
var _focus := Vector3(0, 26, 27)
var _w := Vector3.ZERO      # blend weights of the map's zones
var _t := 0.0
var _last_grass := Vector2(1e9, 1e9)
var _dirty := true
var _safe := Vector3.INF
var _safe_t := 0.0
var _wx := "fair"
var _wx_now := PackedFloat32Array([0, 0, 0.05, 0, 0, 0.34, 0])
var _wx_from := PackedFloat32Array([0, 0, 0.05, 0, 0, 0.34, 0])
var _wx_t := 1.0
var _wx_secs := 6.0
var _wx_next := 240.0
var _wet := 0.0
var _flash := 0.0
var _bolt_t := 4.0
var _sky_names := ["", ""]
var _probe_key := Vector3.ZERO
static var _shared := {}     # textures stay in memory between maps

var _clock := 0      ## load timing, printed with the user argument timing=1
func _ready() -> void:
	_clock = Time.get_ticks_msec() if OS.get_cmdline_user_args().has("timing=1") else 0
	for g in [["wetness", 0.0], ["world_wind", 0.34]]:
		if not ProjectSettings.has_setting("shader_globals/" + g[0]) and not _shared.has(g[0]): RenderingServer.global_shader_parameter_add(g[0], RenderingServer.GLOBAL_VAR_TYPE_FLOAT, g[1]); _shared[g[0]] = true
	soft = RenderingServer.get_video_adapter_name().to_lower().contains("llvmpipe")
	_setup()
	if _clock: print("T _setup             %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	data = (load(data_dir + "layout.json") as JSON).data
	ox = data["origin"][0]; oz = data["origin"][1]; nx = int(data["origin"][2]); nz = int(data["origin"][3])
	heights = (load(_tex("height")) as Image).get_data().to_float32_array()
	_decks = data["decks"]
	_make_materials()
	if _clock: print("T _make_materials    %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_environment()
	if _clock: print("T _make_environment  %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_ground()
	if _clock: print("T _make_ground       %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_place(data)
	if _clock: print("T _place             %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_colliders(data)
	if _clock: print("T _make_colliders    %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_lamps(data["lights"])
	if _clock: print("T _make_lamps        %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_grass()
	if _clock: print("T _make_grass        %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_particles()
	if _clock: print("T _make_particles    %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	_make_probes()
	if _clock: print("T _make_probes       %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	for n in get_node("Markers").get_children():
		if n.is_in_group("portal"): _place_gate(self, (n as Node3D).transform * Transform3D(Basis().scaled(Vector3.ONE * 0.56), Vector3(0, 2.45, 0)))
	_extra()
	if _clock: print("T _extra             %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	var sp := get_node_or_null("Markers/PlayerSpawn") as Node3D
	if sp: _focus = sp.position
	set_quality(int(Game.settings["quality"]))
	if _clock: print("T set_quality        %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()
	set_time_of_day(time_of_day)
	_blend(1.0)
	if _clock: print("T _blend             %5d ms" % (Time.get_ticks_msec() - _clock)); _clock = Time.get_ticks_msec()

# ---------------------------------------------------------------- what a map overrides
func _setup() -> void: pass                                   ## set data_dir, kind, time_of_day, void_y
func _make_ground() -> void: _make_terrain()
func _extra() -> void: pass
func _zone_weights(_p: Vector3) -> Vector3: return Vector3.ZERO
func _tune(_m: Dictionary) -> void: pass                       ## bend the mood dictionary by _w
func _fx_state(_m: Dictionary, _lamp: float) -> void: pass
func _meadow() -> Dictionary: return {}                        ## other uniforms for ground and grass
func _leaf_tones() -> Dictionary: return {}                     ## other rows for some of LEAVES
func _place_special(_parent: Node3D, _kit: String, _list: Array) -> bool: return false
func _probe_list() -> Array: return []                          ## [centre, size, interior]
func _forecast() -> Array: return ["clear", "fair", "fair", "overcast"]   ## what the automatic weather picks from, by zone
func zone_at(_p: Vector3) -> String: return ""
func area_at(p: Vector3) -> String: return zone_at(p).capitalize()       ## the name people use for this spot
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

## clear, fair, overcast, fog, rain, storm, snow. The change takes `seconds`; surfaces dry slower than they get wet.
func set_weather(kind_: String, seconds := 6.0) -> void:
	if not WEATHER.has(kind_): push_warning("no such weather: " + kind_); return
	_wx_from = _wx_now.duplicate(); _wx_t = 0.0; _wx_secs = maxf(seconds, 0.001); _wx = kind_; _wx_next = 600.0
	if seconds <= 0.0: _step_weather(1.0); _wet = WEATHER[kind_][6]
	_dirty = true; weather_changed.emit(_wx)

func weather() -> String: return _wx

func _step_weather(dt: float) -> void:
	if auto_weather:
		_wx_next -= dt
		if _wx_next <= 0.0:
			var l := _forecast(); var k: String = l[randi() % l.size()]
			if k != _wx: set_weather(k, 40.0)
			_wx_next = randf_range(180.0, 420.0)
	if _wx_t < 1.0:
		_wx_t = minf(_wx_t + dt / _wx_secs, 1.0); var k := smoothstep(0.0, 1.0, _wx_t)
		for i in 7: _wx_now[i] = lerpf(_wx_from[i], WEATHER[_wx][i], k)
		_dirty = true
	var goal := maxf(_wx_now[6] if _wx_now[3] > 0.05 or _wx in ["fog", "snow"] else 0.0, 0.0); var rate := dt / (minf(_wx_secs, 25.0) if goal > _wet else 90.0)
	_wet = move_toward(_wet, goal, rate)
	RenderingServer.global_shader_parameter_set("wetness", _wet); RenderingServer.global_shader_parameter_set("world_wind", _wx_now[5])
	if _wx_now[1] > 0.8:
		_bolt_t -= dt
		if _bolt_t < 0.0: _bolt_t = randf_range(5.0, 16.0); _flash = randf_range(0.6, 1.0); lightning.emit(_flash)
	if _flash > 0.0:
		_flash = maxf(_flash - dt * 2.6, 0.0); var f := _flash * (0.6 + 0.4 * sin(_t * 70.0)); _sky.set_shader_parameter("flash", f * 0.7); _env.background_energy_multiplier = 1.0 + f * 1.5
		if _flash == 0.0: _env.background_energy_multiplier = 1.0

## 0 low, 1 medium, 2 high, 3 ultra
func set_quality(q: int) -> void:
	quality = clampi(q, 0, 3)
	var vp := get_viewport()
	if vp:
		vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_4X][quality]
		vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if quality < 2 else Viewport.SCREEN_SPACE_AA_DISABLED
	RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096, 8192][quality], true)
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][quality])
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if quality < 1 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	_sun.directional_shadow_max_distance = [70.0, 110.0, 160.0, 240.0][quality]
	_sun.directional_shadow_split_1 = 0.16 if quality < 1 else 0.07
	var real := RenderingServer.get_current_rendering_method() == "forward_plus"
	_env.glow_enabled = quality > 0
	_env.ssao_enabled = real and quality > 0; _env.ssil_enabled = real and quality > 1; _env.ssr_enabled = real and quality > 2; _env.volumetric_fog_enabled = real and quality > 1
	if real:
		RenderingServer.environment_set_ssao_quality([RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, RenderingServer.ENV_SSAO_QUALITY_LOW, RenderingServer.ENV_SSAO_QUALITY_MEDIUM, RenderingServer.ENV_SSAO_QUALITY_HIGH][quality], quality < 3, 0.5, 2, 50.0, 300.0)
		RenderingServer.environment_set_volumetric_fog_volume_size([48, 64, 80, 128][quality], [32, 48, 64, 96][quality])
	for g in _grass:
		var mm: MultiMesh = g[2]
		mm.visible_instance_count = int(mm.instance_count * [0.30, 0.60, 1.0, 1.0][quality])
		(g[3] as ShaderMaterial).set_shader_parameter("r_out", g[4] * [0.55, 0.8, 1.0, 1.25][quality])
		for c in g[1]: (c[0] as Node3D).set_meta("off", quality == 0 and maxi(absi(c[1]), absi(c[2])) > 1)
	_last_grass = Vector2(1e9, 1e9)
	for k in _fx:
		if _fx[k] is GPUParticles3D: (_fx[k] as GPUParticles3D).amount_ratio = [0.35, 0.65, 1.0, 1.0][quality]
	if _fx.has("shafts"): (_fx["shafts"] as Node3D).visible = quality > 0
	for l in _lamps: (l[0] as OmniLight3D).distance_fade_begin = [22.0, 34.0, 48.0, 70.0][quality]
	_dirty = true

# ---------------------------------------------------------------- per frame
func _process(dt: float) -> void:
	_t += dt
	if day_minutes > 0.0:
		time_of_day = fposmod(time_of_day + dt * 24.0 / (day_minutes * 60.0), 24.0)
		if Engine.get_process_frames() % 20 == 0: _dirty = true
	for r in _rings:
		var n: Node3D = r[0]
		n.rotation = r[1] + r[2] * _t
		n.position.y = r[3] + sin(_t * 0.9 + r[4]) * 0.06
	for s in _spins: (s[0] as Node3D).rotate_object_local(s[1], TAU * s[2] * dt * (0.5 + 1.5 * _wx_now[5]))
	_step_weather(dt)
	_blend(1.0 - exp(-dt * 1.4))
	for k in _fx: if k != "rain" and k != "flakes": (_fx[k] as Node3D).global_position = _focus + Vector3(0, 0.0 if k == "shafts" else 3.0, 0)
	_move_grass()
	for l in _lamps:
		if l[2]: (l[0] as OmniLight3D).light_energy = l[1] * _lamp_power() * (0.85 + 0.15 * sin(_t * 9.0 + l[3]) * sin(_t * 5.7 + l[3] * 2.0))

func _lamp_power() -> float:
	var n := smoothstep(17.4, 18.8, time_of_day) if time_of_day > 12.0 else 1.0 - smoothstep(5.2, 6.8, time_of_day)
	return clampf(maxf(n, _wx_now[1] * 0.75), 0.0, 1.0)

func _turn_to(sky: String, dir: Vector3) -> float: return SKY_SUN[sky][0] - atan2(dir.x, -dir.z) / TAU

func _blend(k: float) -> void:
	var target := _zone_weights(_focus)
	if not _dirty and _w.distance_squared_to(target) < 1e-6: return
	_w = target if _dirty and k >= 1.0 else _w.lerp(target, k)
	_dirty = false
	var t := (time_of_day - 6.0) / 12.0 * PI
	var up := sin(t)
	var night := 1.0 - smoothstep(-0.20, -0.02, up); var day := smoothstep(0.20, 0.50, up); var gold := clampf(1.0 - night - day, 0.0, 1.0)
	var over: float = _wx_now[0]; var dark: float = _wx_now[1]; var mist: float = _wx_now[2]
	var m := {night = night, day = day, gold = gold, over = over, dark = dark, mist = mist, sun_energy = 2.15 * day + 2.0 * gold + 0.42 * night, sky_energy = 1.0, fog_begin = 40.0, fog_end = 1300.0, fog_max = 0.70, fog_curve = 1.0, vol = 0.004, aurora = 0.0, stars = night * (1.0 - over), moon = night * (1.0 - over), eclipse = 0.0, glow = 0.35, sat = 1.04, contrast = 1.06, exposure = 0.98, shafts = 0.05 * day + 0.10 * gold, tint = Vector3.ONE, haze_amount = 0.55, bounce_energy = 0.28}
	m.sun_dir = Vector3(cos(t) * 0.80, maxf(pow(maxf(up, 0.0), 0.8) * 0.86, 0.13), 0.62).normalized()
	m.moon_dir = Vector3(-0.42, 0.42, -0.62).normalized()
	m.light_dir = m.sun_dir if up > -0.06 else Vector3(-0.45, 0.80, 0.42).normalized()
	for key in MOODS: m[key] = _mix3(MOODS[key], day, gold, night)
	# clouds take the sun away and grey everything
	m.sun_energy *= lerpf(1.0, 0.20, over) * lerpf(1.0, 0.5, dark); m.shafts *= 1.0 - over
	var grey := Color("9aa3ab").lerp(Color("5a646e"), dark) * lerpf(1.0, 0.16, night); grey.a = 1.0
	for key in ["fog", "haze"]: m[key] = (m[key] as Color).lerp(grey, over * 0.92)
	m.bounce = (m.bounce as Color).lerp(grey, over * 0.7); m.sun = (m.sun as Color).lerp(Color("dfe6ec"), over * 0.8)
	m.fog_end = lerpf(m.fog_end, 260.0, mist * mist); m.fog_begin = lerpf(m.fog_begin, 4.0, mist); m.fog_max = lerpf(m.fog_max, 0.97, mist); m.fog_curve = lerpf(1.0, 0.75, mist); m.vol = lerpf(m.vol, 0.022, mist * mist)
	var fair := 1.0 if _wx in ["fair", "clear"] and _wx != "clear" else (0.0 if _wx == "clear" else 1.0)
	m.skies = {clear = day * (1.0 - over) * (1.0 - fair), fair = day * (1.0 - over) * fair, gold = gold * (1.0 - over), overcast = over * (1.0 - dark) * (1.0 - night), storm = over * dark * (1.0 - night) + over * night * 0.9, night = night * (1.0 - over * 0.9)}
	_tune(m)
	var l := []
	for n in m.skies: l.append([m.skies[n], n])
	l.sort_custom(func(a, b): return a[0] > b[0])
	var a: String = l[0][1]; var b: String = l[1][1]; var mix_: float = l[1][0] / maxf(l[0][0] + l[1][0], 1e-4)
	if a > b: var q := a; a = b; b = q; mix_ = 1.0 - mix_       # a stable order, so the pair does not swap back and forth
	if _sky_names[0] != a: _sky.set_shader_parameter("sky_a", _res(DIR + "tex/sky_%s.res" % a)); _sky_names[0] = a
	if _sky_names[1] != b: _sky.set_shader_parameter("sky_b", _res(DIR + "tex/sky_%s.res" % b)); _sky_names[1] = b
	var gn := func(s: String) -> float: return SKY_SUN[s][1] * (lerpf(1.0, 0.10, night) if s in ["storm", "overcast"] else 1.0) * m.sky_energy
	_sky.set_shader_parameter("blend", mix_); _sky.set_shader_parameter("turn", Vector2(_turn_to(a, m.moon_dir if a == "night" else m.sun_dir), _turn_to(b, m.moon_dir if b == "night" else m.sun_dir)))
	_sky.set_shader_parameter("gain_a", m.tint * gn.call(a)); _sky.set_shader_parameter("gain_b", m.tint * gn.call(b))
	for p in ["sun_dir", "moon_dir", "stars", "eclipse", "aurora", "haze", "haze_amount"]: _sky.set_shader_parameter(p, m[p])
	_sky.set_shader_parameter("ground", (m.bounce as Color) * 0.7); _sky.set_shader_parameter("sun_col", m.sun); _sky.set_shader_parameter("sun_power", (day + gold) * (1.0 - over) * (1.0 - m.eclipse))
	_sun.basis = Basis.looking_at(-(m.light_dir as Vector3), Vector3.UP); _sun.light_color = m.sun; _sun.light_energy = m.sun_energy; _sun.light_angular_distance = lerpf(0.5, 4.0, over)
	for g in [["toon_ambient", m.bounce], ["toon_sky", m.haze]]: if ProjectSettings.has_setting("shader_globals/" + g[0]): RenderingServer.global_shader_parameter_set(g[0], g[1])
	_env.ambient_light_color = m.bounce; _env.ambient_light_energy = 1.0; _env.ambient_light_sky_contribution = 1.0 - m.bounce_energy
	_env.fog_light_color = m.fog; _env.fog_density = m.fog_max; _env.fog_depth_begin = m.fog_begin; _env.fog_depth_end = m.fog_end; _env.fog_depth_curve = m.fog_curve; _env.fog_sun_scatter = 0.12 * (1.0 - over)
	_env.volumetric_fog_density = m.vol; _env.volumetric_fog_albedo = (m.fog as Color).lerp(Color.WHITE, 0.4); _env.volumetric_fog_ambient_inject = 0.25
	_env.glow_intensity = m.glow; _env.adjustment_saturation = m.sat; _env.adjustment_contrast = m.contrast; _env.tonemap_exposure = m.exposure
	var lp := _lamp_power()
	if _mats.has("Glow"): (_mats["Glow"] as ShaderMaterial).set_shader_parameter("lamp", lp)
	for q in _lamps: if not q[2]: (q[0] as OmniLight3D).light_energy = q[1] * lp
	for n in _fx: if _fx[n].has_meta("pm"): (_fx[n].get_meta("pm") as ShaderMaterial).set_shader_parameter("bright", lerpf(1.0, 0.5, night))
	if _fx.has("shafts"): var ld: Vector3 = m.light_dir; var cs := ld.cross(Vector3.UP).normalized(); (_fx["shafts"] as Node3D).basis = Basis(cs, ld, cs.cross(ld)); _shaft_mat.set_shader_parameter("power", m.shafts); _shaft_mat.set_shader_parameter("col", m.sun)
	_rain_state(_wx_now[3], maxf(_wx_now[4], m.get("flakes", 0.0)), night)
	var key2 := Vector3(m.sun_energy, over + dark * 2.0, lp + night * 3.0)
	if key2.distance_to(_probe_key) > 0.12 and (_wx_t >= 1.0 or _probe_key == Vector3.ZERO): _probe_key = key2; for p in _probes: (p as Node3D).position.y += 0.001 if Engine.get_process_frames() % 2 else -0.001   # a nudge renders the reflections again
	_fx_state(m, lp)

func _rain_state(r: float, s: float, night: float) -> void:
	for d in [["rain", r], ["flakes", s]]:
		if not _fx.has(d[0]): continue
		var mi: MultiMeshInstance3D = _fx[d[0]]; mi.visible = d[1] > 0.01
		var mm := mi.material_override as ShaderMaterial; mm.set_shader_parameter("amount", d[1]); mm.set_shader_parameter("glow", lerpf(0.30, 0.06, night)); mm.set_shader_parameter("slant", Vector3(0.85, 0, 0.4) * (0.05 + 0.32 * _wx_now[5]) * (3.0 if d[0] == "flakes" else 1.0))

func _mix3(c: Array, day: float, gold: float, night: float) -> Color:
	var a := Color(c[0]); var b := Color(c[1]); var d := Color(c[2])
	return Color(a.r * day + b.r * gold + d.r * night, a.g * day + b.g * gold + d.g * night, a.b * day + b.b * gold + d.b * night)

# ---------------------------------------------------------------- materials
func _tex(n: String) -> String: return data_dir + ("tex/" if data_dir == DIR else "") + n + ".res"

static var soft := false     ## software renderer (our test machine): it cannot sample packed textures at any speed, so they are unpacked first

func _res(p: String) -> Resource:
	if not _shared.has(p):
		var r := load(p)
		if soft and r is ImageTexture:
			var im := (r as ImageTexture).get_image()
			if im.is_compressed(): im.decompress(); r = ImageTexture.create_from_image(im)
		_shared[p] = r
	return _shared[p]

func _array(k: String) -> Texture2DArray:   # 24 scanned layers in one array
	var key := "array_" + k
	if not _shared.has(key):
		var im: Array[Image] = []
		for i in 24:
			var one := load(DIR + "tex/pbr/%s%02d.res" % [k, i]) as Image
			if soft: one = one.duplicate(); one.decompress()
			im.append(one)
		var t := Texture2DArray.new(); t.create_from_images(im); _shared[key] = t
	return _shared[key]

func _shader(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_%s.gdshader" % n)
	for u in m.shader.get_shader_uniform_list():
		match String(u["name"]):
			"pbr_a": m.set_shader_parameter("pbr_a", _array("a"))
			"pbr_n": m.set_shader_parameter("pbr_n", _array("n"))
			"height_map": m.set_shader_parameter("height_map", _mats["_height"])
			"splat_map": m.set_shader_parameter("splat_map", _mats["_splat"])
			"splat2_map": if _mats.has("_splat2"): m.set_shader_parameter("splat2_map", _mats["_splat2"])
			"normal_map": if _mats.has("_tnormal"): m.set_shader_parameter("normal_map", _mats["_tnormal"])
			"wave_n": m.set_shader_parameter("wave_n", _res(DIR + "tex/waves.res"))
			"map_kind": m.set_shader_parameter("map_kind", kind)
			"origin": m.set_shader_parameter("origin", Vector2(ox, oz))
			"msize": m.set_shader_parameter("msize", Vector2(nx, nz))
		if _meadow().has(u["name"]): m.set_shader_parameter(u["name"], _meadow()[u["name"]])
	return m

func _leaf(picture: String, sway: float, snowy: float, t1: String, t2: String, gain: float) -> ShaderMaterial:
	var m := _shader("foliage"); m.set_shader_parameter("leaf", _res(DIR + "tex/leaf_%s.res" % picture)); m.set_shader_parameter("leaf_n", _res(DIR + "tex/leaf_%s_n.res" % picture)); m.set_shader_parameter("sway", sway); m.set_shader_parameter("snowy", snowy); m.set_shader_parameter("tint", Color(t1)); m.set_shader_parameter("tint2", Color(t2)); m.set_shader_parameter("gain", gain); return m

func _make_materials() -> void:
	_mats["_height"] = ImageTexture.create_from_image(load(_tex("height")) as Image)
	_mats["_splat"] = load(_tex("splat"))
	for n in ["splat2", "tnormal"]: if ResourceLoader.exists(_tex(n)): _mats["_" + n] = load(_tex(n))
	for n in ["Solid", "Cloth", "Glow", "Ice", "Fall", "Portal", "Glass", "Terrain"]: _mats[n] = _shader(n.to_lower())
	var tm: ShaderMaterial = _mats["Terrain"]; var fl := "royal" if kind > 1.5 else "plaza"; tm.set_shader_parameter("slab_a", _res(DIR + "tex/%s_a.res" % fl)); tm.set_shader_parameter("slab_n", _res(DIR + "tex/%s_n.res" % fl))
	if not _mats.has("_tnormal"): tm.set_shader_parameter("use_mesh", 1.0)
	if data.has("arena"): var ar: Array = data["arena"]; tm.set_shader_parameter("arena", Vector4(ar[0], ar[1], ar[2], ar[3]))
	for l: String in LEAVES: var d: Array = _leaf_tones().get(l, LEAVES[l]); _mats["Leaf_" + l] = _leaf(d[0], d[1], d[2], d[3], d[4], d[5])
	var w := _shader("water"); w.set_shader_parameter("wave", 0.0); w.set_shader_parameter("scale", 0.35); w.set_shader_parameter("foam_w", 0.10); w.set_shader_parameter("choppy", 0.35)
	_mats["Water"] = w; _waters.append(w)

const SCAN_LOOK := {dutch_ship_medium_sails = [1.0, 0.8, 1.0], boulder_03 = [1.35, 0.35, 0.35], boulder_02 = [1.2, 0.5, 0.25], drone_rock_02 = [1.25, 0.45, 0.45], mountainside = [1.45, 0.40, 0.40], rock_face_02 = [1.05, 0.65, 0.35], rock_moss_set_01 = [1.10, 0.65, 0.45], rock_moss_set_02 = [1.10, 0.65, 0.35], horse_statue_01 = [0.62, 0.6, 0.0], horse_statue_01_base = [0.8, 0.4, 0.0], marble_bust_01 = [0.80, 0.8, 0.0], modular_wooden_pier_planks = [1.25, 0.9, 0.0], modular_wooden_pier_poles = [1.2, 0.9, 0.0]}   # gain, saturation, moss
func _scan(n: String) -> Material:   # material of a scanned model, made when first used
	var key := "Scan_" + n
	if _mats.has(key): return _mats[key]
	var p := PBR + "world_" + n
	if n == "plain": var s := StandardMaterial3D.new(); s.albedo_color = Color("d8cbb0"); s.roughness = 0.6; _mats[key] = s
	elif ResourceLoader.exists(p + "_col.png"):   # cut-out: sails and nets
		var s := StandardMaterial3D.new(); s.albedo_texture = load(p + "_col.png"); s.normal_enabled = true; s.normal_texture = load(p + "_nrm.jpg"); s.orm_texture = null; s.roughness = 0.9; s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; s.alpha_scissor_threshold = 0.4; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.backlight_enabled = true; s.backlight = Color(0.25, 0.22, 0.17); _mats[key] = s
	else:
		var m := _shader("scan"); m.set_shader_parameter("t_col", load(p + "_col.jpg"))
		if ResourceLoader.exists(p + "_nrm.jpg"): m.set_shader_parameter("t_nrm", load(p + "_nrm.jpg"))
		if ResourceLoader.exists(p + "_orm.jpg"): m.set_shader_parameter("t_orm", load(p + "_orm.jpg"))
		var l: Array = SCAN_LOOK.get(n, [1.0, 1.0, 0.0]); m.set_shader_parameter("gain", l[0]); m.set_shader_parameter("sat", l[1]); m.set_shader_parameter("moss", l[2] if kind < 1.5 else 0.0)
		if n in ["drone_rock_02", "mountainside", "rock_face_02", "boulder_03"]: m.set_shader_parameter("detail", 0.55)
		_mats[key] = m
	return _mats[key]

func _mesh_of(kit: String) -> Array:  # [[name, Mesh], ...]
	if _kits.has(kit): return _kits[kit]
	var out: Array = []
	if JOINED.has(kit):
		var by := {}
		for k: Array in JOINED[kit]:
			var x := Transform3D(Basis(Vector3.UP, k[4]).scaled(Vector3.ONE * k[5]), Vector3(k[1], k[2], k[3])) if k.size() > 1 else Transform3D()
			for m in _mesh_of(k[0]):
				for i in (m[1] as Mesh).get_surface_count():
					var mt := (m[1] as Mesh).surface_get_material(i)
					if not by.has(mt): var st := SurfaceTool.new(); by[mt] = st
					(by[mt] as SurfaceTool).append_from(m[1], i, x)
		var am := ArrayMesh.new()
		for mt in by: (by[mt] as SurfaceTool).commit(am); am.surface_set_material(am.get_surface_count() - 1, mt)
		out.append([kit, am]); _kits[kit] = out; return out
	if REDRESS.has(kit):
		for m in _mesh_of(REDRESS[kit][0]):
			var c := (m[1] as Mesh).duplicate() as Mesh
			for i in c.get_surface_count(): if c.surface_get_material(i) == _mats[REDRESS[kit][1]]: c.surface_set_material(i, _mats[REDRESS[kit][2]])
			out.append([m[0], c])
		_kits[kit] = out; return out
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
			elif key.begins_with("Scan_"): m.surface_set_material(i, _scan(key.substr(5)))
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
				var buf := PackedFloat32Array(); buf.resize(xs.size() * 12)   # in one piece: instance by instance makes the video card wait every time
				for i in xs.size(): _row(buf, i * 12, Transform3D(xs[i].basis, xs[i].origin - c))
				mm.buffer = buf
				var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.position = c; (nat if natural else arch).add_child(mi)
				if kit in far_kits: mi.visibility_range_begin = 78.0
				elif TREES.has(kit): mi.visibility_range_end = 78.0
				elif kit in SMALL: mi.visibility_range_end = 75.0
				elif kit in ["bush_a", "bush_b", "bush_autumn", "bush_ghost", "vine_row", "palm_young", "stump", "trunk", "rock_m0", "rock_m1", "rock_flat", "rock_gold"]: mi.visibility_range_end = 190.0
				elif not natural and diag < 14.0: mi.visibility_range_end = clampf(diag * 48.0, 70.0, 420.0) + 34.0
				if kit in NO_SHADOW: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

static func _row(b: PackedFloat32Array, o: int, t: Transform3D) -> void:
	b[o] = t.basis.x.x; b[o + 1] = t.basis.y.x; b[o + 2] = t.basis.z.x; b[o + 3] = t.origin.x; b[o + 4] = t.basis.x.y; b[o + 5] = t.basis.y.y; b[o + 6] = t.basis.z.y; b[o + 7] = t.origin.y; b[o + 8] = t.basis.x.z; b[o + 9] = t.basis.y.z; b[o + 10] = t.basis.z.z; b[o + 11] = t.origin.z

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
	_solid = StaticBody3D.new(); _solid.name = "Solid"; _solid.collision_layer = 1; _solid.collision_mask = 0   # joins the tree last: adding shapes one by one to a live body is very slow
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
	for kit: String in TREES:
		for e in d["kits"].get(kit, []):
			if absf(e[0]) > 178.0: continue
			var cy := CylinderShape3D.new(); cy.radius = float(TRUNK[kit.get_slice("_", 0)]) * e[4]; cy.height = 5.0
			var n := CollisionShape3D.new(); n.shape = cy; n.position = Vector3(e[0], e[1] + 2.2, e[2]); _solid.add_child(n)
	for b in d.get("bridges", []): _bridge_body(b)
	# low borders where the land simply stops (cliff tops above the sea, city rim, valley rims)
	for w in d["walls"]:
		var yaw: float = w[3] if w.size() > 5 else (0.0 if w[3] == 0 else PI * 0.5)
		_add_box(Transform3D(Basis(Vector3.UP, yaw), Vector3(w[0], w[1] + 3.5, w[2])), Vector3(w[5] if w.size() > 5 else 4.1, (w[4] if w.size() <= 5 else 5.0) + 7.0, 0.3))   # tall enough for a double jump
	add_child(_solid)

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
	var cols := {w = Color("ffab5c"), f = Color("ff8a3c"), t = Color("5fb8c8"), v = Color("8a5ad8"), i = Color("6aa8e0"), p = Color("ffb070")}
	for d in list:
		var l := OmniLight3D.new(); l.position = Vector3(d[0], d[1], d[2]); l.omni_range = float(d[4]) * 1.35; l.omni_attenuation = 1.3; l.light_color = cols[d[5]]
		l.distance_fade_enabled = true; l.distance_fade_begin = 48.0; l.distance_fade_length = 16.0; l.light_specular = 0.6; l.light_volumetric_fog_energy = 1.4
		root.add_child(l); _lamps.append([l, float(d[3]) * 2.1, d[5] == "f", float(d[0])])

func _make_environment() -> void:
	_env = Environment.new()
	_sky = ShaderMaterial.new(); _sky.shader = load("res://shaders/world_sky.gdshader")
	var sky := Sky.new(); sky.sky_material = _sky; sky.radiance_size = Sky.RADIANCE_SIZE_64 if soft else Sky.RADIANCE_SIZE_256; sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	_env.background_mode = Environment.BG_SKY; _env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; _env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_env.tonemap_mode = Environment.TONE_MAPPER_AGX; _env.tonemap_exposure = 1.0
	_env.glow_enabled = true; _env.glow_bloom = 0.0; _env.glow_hdr_threshold = 1.25; _env.glow_hdr_scale = 2.0; _env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE; _env.glow_intensity = 0.35
	_env.fog_enabled = true; _env.fog_mode = Environment.FOG_MODE_DEPTH; _env.fog_sky_affect = 0.0; _env.fog_aerial_perspective = 0.0
	_env.ssao_radius = 1.4; _env.ssao_intensity = 2.2; _env.ssao_power = 1.6; _env.ssao_light_affect = 0.12; _env.ssil_radius = 4.0; _env.ssil_intensity = 0.8; _env.ssr_max_steps = 48; _env.ssr_fade_in = 0.2; _env.ssr_fade_out = 2.0
	_env.volumetric_fog_length = 120.0; _env.volumetric_fog_anisotropy = 0.55; _env.volumetric_fog_detail_spread = 2.0; _env.volumetric_fog_sky_affect = 0.0; _env.volumetric_fog_gi_inject = 0.0
	_env.adjustment_enabled = true
	var we := WorldEnvironment.new(); we.environment = _env; add_child(we)
	_sun = DirectionalLight3D.new(); _sun.name = "Sun"; _sun.shadow_enabled = true; _sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; _sun.directional_shadow_max_distance = 160.0
	_sun.directional_shadow_split_1 = 0.07; _sun.directional_shadow_split_2 = 0.20; _sun.directional_shadow_split_3 = 0.48; _sun.directional_shadow_blend_splits = true; _sun.shadow_blur = 1.0; _sun.light_angular_distance = 0.5; _sun.shadow_normal_bias = 1.6; _sun.shadow_bias = 0.04
	_sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child(_sun)

## Reflections for armour, water and wet stone: one frozen picture of the surroundings per place, taken again when the light changes.
func _make_probes() -> void:
	for d in _probe_list():
		if soft and _probes.size() > 0: break
		var p := ReflectionProbe.new(); p.position = d[0]; p.size = d[1]; p.update_mode = ReflectionProbe.UPDATE_ONCE; p.max_distance = 120.0; p.enable_shadows = true; p.box_projection = d[2]; p.interior = d[2]; p.blend_distance = 3.0; p.intensity = 1.0
		p.ambient_mode = ReflectionProbe.AMBIENT_ENVIRONMENT
		if d.size() > 3: p.ambient_mode = ReflectionProbe.AMBIENT_COLOR; p.ambient_color = d[3]; p.ambient_color_energy = d[4]
		add_child(p); _probes.append(p)

# ---------------------------------------------------------------- grass
func _make_grass() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for def in [["grass_clump", 12.0, 900, 3, 0.0, 36.0], ["grass_far", 24.0, 1500, 3, 29.0, 86.0]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D
		var ms := _mesh_of(def[0]); if ms.is_empty(): continue
		var m := _shader("grass"); m.set_shader_parameter("leaf", _res(DIR + "tex/leaf_grass.res")); m.set_shader_parameter("r_in", def[4]); m.set_shader_parameter("r_out", def[5])
		mm.mesh = ms[0][1]; mm.instance_count = def[2]
		var gb := PackedFloat32Array(); gb.resize(int(def[2]) * 12)
		for i in def[2]:
			var a := rng.randf() * TAU; var s := rng.randf_range(0.80, 1.35)
			_row(gb, i * 12, Transform3D(Basis(Vector3.UP, a).scaled(Vector3(s, s, s)), Vector3(rng.randf() * def[1], 0, rng.randf() * def[1])))
		mm.buffer = gb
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
	_fx["motes"] = _particles(70, 9.0, Vector3(16, 5, 16), Vector3(0.25, 0.05, 0.1), 0.25, 0.012, [Color("fff3d8")], 0.5)
	_make_rain(); _make_shafts()

## small cards, each in one of several colours. glow 0 = lit by the scene
func _particles(n: int, life: float, box: Vector3, vel: Vector3, spread: float, size: float, cols: Array, turb: float, spin := 180.0, glow := 0.4, soft := true) -> GPUParticles3D:
	var g := GPUParticles3D.new(); g.amount = n; g.lifetime = life; g.preprocess = life; g.local_coords = false; g.fixed_fps = 30; g.visibility_aabb = AABB(-box * 1.6, box * 3.2)
	var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = box; p.direction = vel.normalized(); p.spread = 18.0; p.initial_velocity_min = vel.length() * (1.0 - spread * 0.5); p.initial_velocity_max = vel.length() * (1.0 + spread * 0.5); p.gravity = Vector3.ZERO
	p.scale_min = 0.6; p.scale_max = 1.4; p.angular_velocity_min = -spin; p.angular_velocity_max = spin; p.angle_min = -180; p.angle_max = 180; p.set_particle_flag(ParticleProcessMaterial.PARTICLE_FLAG_ROTATE_Y, not soft)
	p.turbulence_enabled = true; p.turbulence_noise_strength = turb; p.turbulence_noise_scale = 4.0; p.turbulence_influence_min = 0.03; p.turbulence_influence_max = 0.10
	var gi := Gradient.new(); var of := PackedFloat32Array(); var cs := PackedColorArray()
	for i in cols.size(): of.append(float(i) / cols.size()); cs.append(cols[i])
	gi.offsets = of; gi.colors = cs; gi.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT; var g1 := GradientTexture1D.new(); g1.gradient = gi; g1.use_hdr = true; p.color_initial_ramp = g1
	var gr := Gradient.new(); gr.offsets = PackedFloat32Array([0.0, 0.1, 0.9, 1.0]); gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)]); var gt := GradientTexture1D.new(); gt.gradient = gr; p.color_ramp = gt
	g.process_material = p
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_mote.gdshader"); m.set_shader_parameter("glow", glow); m.set_shader_parameter("soft", 1.0 if soft else 0.0); g.set_meta("pm", m)
	var q := QuadMesh.new(); q.size = Vector2(size, size * (1.0 if soft else 0.6)) * 2.0; q.material = m; g.draw_pass_1 = q
	if soft: g.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g)
	return g

func _emit(n: String, on: bool) -> void:
	if _fx.has(n) and (_fx[n] as GPUParticles3D).emitting != on: (_fx[n] as GPUParticles3D).emitting = on

func _make_rain() -> void:   # drops and flakes live in a box that wraps round the camera
	var q := QuadMesh.new(); q.size = Vector2(2, 1)
	for d in [["rain", 5200, 13.0, 0.62, 0.0065, Vector3(24, 14, 24), Color("b8c8d6"), 0.34], ["flakes", 4200, 1.7, 0.022, 0.022, Vector3(26, 12, 26), Color("f2f6fa"), 0.85]]:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = d[1]; var r := RandomNumberGenerator.new(); r.seed = 3; var rb := PackedFloat32Array(); rb.resize(int(d[1]) * 16)
		for i in d[1]: _row(rb, i * 16, Transform3D()); rb[i * 16 + 12] = r.randf(); rb[i * 16 + 13] = r.randf(); rb[i * 16 + 14] = r.randf(); rb[i * 16 + 15] = float(i) / d[1]
		mm.buffer = rb
		var mi := _fx_cards(mm, "rain", AABB(Vector3.ONE * -9000.0, Vector3.ONE * 18000.0)); var m := mi.material_override as ShaderMaterial; m.set_shader_parameter("fall", d[2]); m.set_shader_parameter("len", d[3]); m.set_shader_parameter("width", d[4]); m.set_shader_parameter("box", d[5]); m.set_shader_parameter("col", d[6]); m.set_shader_parameter("alpha", d[7]); mi.visible = false; _fx[d[0]] = mi

func _make_shafts() -> void:
	var q := QuadMesh.new(); q.size = Vector2(1, 1); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = 14
	for i in 14:
		var a := i * 2.4; var r := 7.0 + i * 1.5; var w := 1.2 + (i * 7 % 5) * 0.55
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, a * 1.7).scaled_local(Vector3(w, 26.0, 1.0)), Vector3(sin(a) * r, 9.0, cos(a) * r))); mm.set_instance_custom_data(i, Color(fmod(i * 0.37, 1.0), 0, 0))
	var mi := _fx_cards(mm, "shaft", AABB(Vector3(-45, -30, -45), Vector3(90, 70, 90))); _shaft_mat = mi.material_override; _fx["shafts"] = mi

func _fx_cards(mm: MultiMesh, shader: String, box: AABB) -> MultiMeshInstance3D:
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/world_%s.gdshader" % shader); mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = box; add_child(mi)
	return mi
