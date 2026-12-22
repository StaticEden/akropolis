class_name CharacterModel
extends Node3D
## Builds a character from race + hair + gear glbs that share one skeleton. Tolerates missing files.
## look: race, build, height, skin, hair (1..12), hair_color, hair_tip (optional), eye_color, eye_style (0 sharp, 1 round), accent.
## set_face(name) holds an expression, set_face("") returns to automatic (follows the animation). Blinking and the talking mouth run by themselves.

const DIR := "res://assets/models/"
const HIDES := {"body": ["Torso", "Arms"], "hands": ["Hands"], "legs": ["Legs"], "feet": ["Feet"]}
const OWN_GLOW := ["grill", "eclipse", "skylander", "kolossus", "royal", "yukata", "techwear", "cafe"]      # sets whose glow colour is part of the design, others glow in the rarity colour
const TUCK := ["ragged_head", "tweaker_head"]      # real hats: only the hair below the brim shows
const LOOPS := ["idle", "walk", "run", "combat_idle", "combat_run", "cast_loop", "fall", "sit", "talk", "twitch_idle", "glide", "ride", "swim", "dance_1", "dance_2", "dance_3", "dance_4", "dance_5", "dance_6"]
const HEAD_SCALE := 1.18
const SIZE := 0.955       # the figure is modelled 1.9 m tall with its long legs
const HAIR_COUNT := 12
const FACES := ["neutral", "blink", "happy", "angry", "surprised", "sad", "smug", "hurt", "dead", "focused"]
## extra dressing per expression: iris size, blush, blush lines, sweat drop, anger mark, gaze
const FACE_FX := {"neutral": {}, "blink": {}, "happy": {"blush": 0.75, "hatch": 0.55}, "angry": {"iris": 0.90, "vein": 1.0, "blush": 0.35}, "surprised": {"iris": 0.74, "blush": 0.2},
	"sad": {"iris": 1.02, "gaze": Vector2(0, -0.05), "blush": 0.45}, "smug": {"blush": 0.45, "gaze": Vector2(0.10, 0.03)}, "hurt": {"blush": 0.6, "sweat": 1.0}, "dead": {"blush": 0.0, "sweat": 0.0}, "focused": {"iris": 0.95, "blush": 0.1}}
const ANIM_FACE := {"hit": "hurt", "die": "dead", "attack_1": "angry", "attack_2": "angry", "attack_3": "angry", "iaijutsu": "focused", "combat_idle": "focused", "combat_run": "focused", "cast_loop": "focused", "cast_release": "angry", "ultimate": "focused", "shield_bash": "angry",
	"cheer": "happy", "victory": "happy", "wave": "happy", "sparkle_cast": "happy", "transform": "surprised", "dance_1": "happy", "dance_2": "smug", "dance_3": "smug", "dance_4": "happy", "dance_5": "happy", "dance_6": "smug", "air_spin": "focused", "dash": "focused"}
const EARS := {"sad": -0.9, "hurt": -1.0, "dead": -1.0, "angry": -0.45, "surprised": 1.0, "happy": 0.7, "focused": 0.4, "smug": 0.3}
const FACE_SHADER := preload("res://shaders/toon_face.gdshader")
const HAIR_SHADER := preload("res://shaders/char_hair.gdshader")
const HAIR_LINE := preload("res://shaders/char_hair_line.gdshader")
const LINE := preload("res://shaders/char_line.gdshader")
const SHADOW := preload("res://shaders/char_shadow.gdshader")
const FACE_ATLAS := "res://assets/textures/face/face_atlas.png"
const IRIS := "res://assets/textures/face/iris.png"

static var _anim_lib: AnimationLibrary = null
static var _line_cache := {}
static var _shadow_mat: ShaderMaterial
var look: Dictionary = {}
var body: Node3D
var skel: Skeleton3D
var player_anim: AnimationPlayer
var gear_nodes := {}      # slot -> Array[Node]
var hair_nodes: Array = []
var weapon_node: Node3D
var current := ""
var cosmetics := {}
var _cos_nodes := {}
var _hidden := {}
var _face_mat: ShaderMaterial
var _hair_mats: Array[ShaderMaterial] = []
var _face_held := ""
var _face_now := ""
var _blink_in := 2.5
var _blink_t := -1.0
var _gaze := Vector2.ZERO
var _gaze_in := 1.5
var _talk_t := 0.0
var _ears: MeshInstance3D
var _ear := 0.0
var _ear_v := 0.0
var _twitch := 0.0
var _sway := Vector3.ZERO
var _sway_v := Vector3.ZERO
var _last_head := Vector3.INF

static func _scene(path: String) -> PackedScene:
	return load(path) as PackedScene if ResourceLoader.exists(path) else null

static func col(v, def := Color.WHITE) -> Color:
	return v if v is Color else (Color(String(v)) if v != null else def)

static func find_type(n: Node, t: String) -> Node:
	if n.is_class(t): return n
	for c in n.get_children():
		var r := find_type(c, t)
		if r: return r
	return null

func setup(d: Dictionary) -> void:
	look = d.duplicate()
	for c in get_children(): 
		remove_child(c); c.queue_free()
	gear_nodes.clear(); hair_nodes.clear(); _cos_nodes.clear(); weapon_node = null; current = ""; _hidden.clear(); _face_mat = null; _ears = null; _hair_mats.clear(); _face_now = ""; _last_head = Vector3.INF
	var ps := _scene(DIR + "characters/race_%s.glb" % d.get("race", "akropolitan"))
	if ps == null: ps = _scene(DIR + "characters/race_akropolitan.glb")
	if ps == null:
		body = _placeholder(); add_child(body); return
	body = ps.instantiate()
	add_child(body)
	scale = Vector3.ONE * float(d.get("height", 1.0)) * SIZE
	skel = find_type(body, "Skeleton3D")
	player_anim = find_type(body, "AnimationPlayer")
	if player_anim == null:
		player_anim = AnimationPlayer.new()
		body.add_child(player_anim)
	player_anim.root_node = player_anim.get_path_to(body)
	_load_anims()
	if _anim_lib and not player_anim.has_animation_library("c"): player_anim.add_animation_library("c", _anim_lib)
	_scale_head()
	_make_face()
	_paint(body, {"Skin": col(d.get("skin")), "Hair": col(d.get("hair_color")), "Accent": col(d.get("accent"))})
	_load_hair()
	_set_build(body)
	_refresh_visibility()
	if not cosmetics.is_empty(): set_cosmetics(cosmetics)
	play("idle")
	_apply_face(true)

func _scale_head() -> void:
	var b := skel.find_bone("head") if skel else -1
	if b >= 0: skel.set_bone_pose_scale(b, Vector3.ONE * HEAD_SCALE)

func _load_anims() -> void:
	if _anim_lib: return
	var ps := _scene(DIR + "characters/anims.glb")
	if ps == null: return
	var inst := ps.instantiate()
	var ap: AnimationPlayer = find_type(inst, "AnimationPlayer")
	if ap == null: inst.free(); return
	var src_root: Node = ap.get_node(ap.root_node)
	var src_skel := find_type(inst, "Skeleton3D")
	var src_path := String(src_root.get_path_to(src_skel))
	var dst_path := String(body.get_path_to(skel))
	_anim_lib = AnimationLibrary.new()
	for n in ap.get_animation_list():
		var a: Animation = ap.get_animation(n).duplicate(true)
		for i in range(a.get_track_count() - 1, -1, -1):
			var p := String(a.track_get_path(i))
			if not p.contains(":") or a.track_get_type(i) == Animation.TYPE_SCALE_3D: a.remove_track(i); continue   # scale belongs to the head size
			a.track_set_path(i, NodePath(p.replace(src_path + ":", dst_path + ":")))
		var nm := String(n).get_file()
		a.loop_mode = Animation.LOOP_LINEAR if nm in LOOPS else Animation.LOOP_NONE
		_anim_lib.add_animation(nm, a)
	inst.free()

func _set_build(n: Node) -> void:
	if n is MeshInstance3D and n.mesh:
		var i: int = n.find_blend_shape_by_name("build")
		if i >= 0: n.set_blend_shape_value(i, float(look.get("build", 0.4)))
	for c in n.get_children(): _set_build(c)

func _paint(n: Node, colors: Dictionary) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(i)
			if m is BaseMaterial3D:
				var key: String = m.resource_name.get_slice(".", 0)
				if key == "Face": continue
				var tone: Color = colors.get(key, m.albedo_color)
				var glow := Color.BLACK
				if key == "Glow": glow = tone if colors.has("Glow") else tone * 0.3; glow.a = 1.0
				elif key == "Accent": glow = tone * float({"cindral": 0.6, "marmoreal": 0.35}.get(look.get("race", ""), 0.0)); glow.a = 1.0
				n.set_surface_override_material(i, _toon(m, key, tone, glow))
	for c in n.get_children(): _paint(c, colors)

## Toon material with the character line (depth pushed, so layered clothes stay clean).
static func _toon(m: BaseMaterial3D, key: String, tone: Color, glow := Color.BLACK) -> Material:
	var t := Toon.material(m, key, tone, glow)
	if t is ShaderMaterial and t.next_pass is ShaderMaterial and t.next_pass.shader != LINE:
		var k := tone.to_html(false)
		if not _line_cache.has(k):
			var l := ShaderMaterial.new(); l.shader = LINE
			l.set_shader_parameter("line", t.next_pass.get_shader_parameter("line"))
			_line_cache[k] = l
		t.next_pass = _line_cache[k]
	return t

## ---- hair
func _load_hair() -> void:
	var id := clampi(int(look.get("hair", 1)), 0, HAIR_COUNT)
	if id == 0 or skel == null: return
	var ps := _scene(DIR + "characters/hair_%02d.glb" % id)
	if ps == null: return
	var c := col(look.get("hair_color"), Color("5a3620"))
	var ember: bool = look.get("race", "") == "cindral" and not look.has("hair_tip")
	var tip := col(look.get("accent"), Color("ff6a1c")) if ember else col(look.get("hair_tip"), Color.from_hsv(fposmod(c.h + (0.012 if c.h < 0.17 or c.h > 0.6 else -0.012), 1.0), c.s * 0.88, minf(c.v * 1.22 + 0.05, 1.0)))
	var hm := ShaderMaterial.new(); hm.shader = HAIR_SHADER
	hm.set_shader_parameter("tint", c); hm.set_shader_parameter("tip", tip); hm.set_shader_parameter("tip_amount", 1.0 if look.has("hair_tip") or ember else 0.6); hm.set_shader_parameter("tip_glow", 0.9 if ember else 0.0)
	var lm := ShaderMaterial.new(); lm.shader = HAIR_LINE
	lm.set_shader_parameter("line", Color.from_hsv(c.h, minf(c.s * 1.1 + 0.1, 0.8), c.v * 0.30))
	hm.next_pass = lm
	_hair_mats = [hm, lm]
	for m in _adopt(ps):
		hair_nodes.append(m)
		for i in m.mesh.get_surface_count():
			var src: Material = m.mesh.surface_get_material(i)
			var key := src.resource_name.get_slice(".", 0) if src else "Hair"
			if key in ["Hair", "HairTip"]: m.set_surface_override_material(i, hm)
			elif src is BaseMaterial3D: m.set_surface_override_material(i, _toon(src, key, col(look.get("accent"), src.albedo_color) if key == "Accent" else src.albedo_color))

## Moves the skinned meshes of a glb onto our skeleton.
func _adopt(ps: PackedScene) -> Array:
	var inst := ps.instantiate()
	var got := []
	for m in inst.find_children("*", "MeshInstance3D", true, false):
		m.get_parent().remove_child(m)
		m.owner = null
		skel.add_child(m)
		m.skeleton = NodePath("..")
		got.append(m)
	inst.queue_free()
	return got

func set_equipment(items: Dictionary) -> void:
	if skel == null: return
	for s in gear_nodes:
		for n in gear_nodes[s]: n.queue_free()
	gear_nodes.clear()
	_hidden.clear()
	for s in items:
		var it: Dictionary = items[s]
		if it.is_empty(): continue
		if s == "weapon": _set_weapon(it); continue
		var ps := _scene(DIR + "gear/%s.glb" % it.get("model", ""))
		if ps == null: continue
		var got := _adopt(ps)
		var dye: Array = it.get("dye", [Color.WHITE, Color.WHITE])
		var glow: Color = it["glow"] if it.get("glow") is Color else (DB.RARITY_COLORS[it.get("rarity", 0)] if int(it.get("rarity", 0)) > 0 and not String(it["model"]).get_slice("_", 0) in OWN_GLOW else Color.BLACK)
		for m in got:
			var cs := {"Skin": col(look.get("skin")), "Primary": col(dye[0]), "Secondary": col(dye[1]), "Accent": col(look.get("accent"))}
			if glow != Color.BLACK: cs["Glow"] = glow
			_paint(m, cs)
			_set_build(m)
		if s == "head":
			if _shadow_mat == null: _shadow_mat = ShaderMaterial.new(); _shadow_mat.shader = SHADOW
			for m in got.duplicate():
				var sh: MeshInstance3D = m.duplicate()
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				for i in sh.mesh.get_surface_count(): sh.set_surface_override_material(i, _shadow_mat)
				skel.add_child(sh); sh.skeleton = NodePath(".."); got.append(sh)
		gear_nodes[s] = got
		if HIDES.has(s):
			for h in HIDES[s]: _hidden[h] = true
		if s == "head" and (not it.get("keep_hair", false) or String(it.get("model", "")) in TUCK): _hidden["hair"] = true
	if not items.has("weapon"): _set_weapon({})
	_refresh_visibility()

func _set_weapon(it: Dictionary) -> void:
	if weapon_node: weapon_node.queue_free(); weapon_node = null
	if it.is_empty() or skel == null: return
	var ps := _scene(DIR + "weapons/%s.glb" % it.get("model", ""))
	var b := skel.find_bone("weapon_R")
	if ps == null or b < 0: return
	var at := BoneAttachment3D.new()
	skel.add_child(at)
	at.bone_name = "weapon_R"
	var wm := ps.instantiate()
	Toon.toonify(wm)
	at.add_child(wm)
	weapon_node = at

func _refresh_visibility() -> void:
	if body == null or skel == null: return
	var geared := gear_nodes.values()
	for m in body.find_children("*", "MeshInstance3D", true, false):
		if m in hair_nodes:
			var under := String(m.name).begins_with("HairUnder")
			m.visible = under if _hidden.has("hair") else not under
			continue
		if m.get_parent() != skel or geared.any(func(a): return m in a): continue
		m.visible = not _hidden.has(String(m.name))

## ---- cosmetics: {head: model id, back: model id, aura: id}. Empty or missing = none.
func set_cosmetics(d: Dictionary) -> void:
	cosmetics = d.duplicate()
	for k in _cos_nodes:
		if is_instance_valid(_cos_nodes[k]): _cos_nodes[k].queue_free()
	_cos_nodes.clear()
	if skel == null: return
	for k in ["head", "back"]:
		var id := String(d.get(k, "")) if d.get(k) != null else ""
		if id == "": continue
		var ps := _scene(DIR + "cosmetics/%s.glb" % id)
		var b := skel.find_bone("head" if k == "head" else "chest")
		if ps == null or b < 0: continue
		var at := BoneAttachment3D.new()
		skel.add_child(at)
		at.bone_name = skel.get_bone_name(b)
		var n := ps.instantiate() as Node3D
		Toon.toonify(n)
		n.transform = Transform3D(skel.get_bone_global_rest(b).basis.orthonormalized().inverse(), Vector3.ZERO) * n.transform
		at.add_child(n)
		var ap: AnimationPlayer = find_type(n, "AnimationPlayer")
		if ap and ap.get_animation_list().size() > 0:
			var an := ap.get_animation_list()[0]
			ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
			ap.play(an)
		_cos_nodes[k] = at
	var aura := String(d.get("aura", "")) if d.get("aura") != null else ""
	if DB.COSMETICS.has(aura):
		var a := Fx.aura(aura, Color(DB.COSMETICS[aura]["color"]))
		add_child(a); _cos_nodes["aura"] = a

## ---- face
func _make_face() -> void:
	var n := body.find_child("Face", true, false) as MeshInstance3D
	if n == null: return
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_face_mat = ShaderMaterial.new(); _face_mat.shader = FACE_SHADER
	if ResourceLoader.exists(FACE_ATLAS): _face_mat.set_shader_parameter("atlas", load(FACE_ATLAS)); _face_mat.set_shader_parameter("iris_tex", load(IRIS))
	_face_mat.set_shader_parameter("eye_color", col(look.get("eye_color"), Color("4aa3df")))
	_face_mat.set_shader_parameter("hair_color", col(look.get("hair_color"), Color("5a3620")))
	_face_mat.set_shader_parameter("skin_color", col(look.get("skin"), Color("e8b48c")))
	_face_mat.set_shader_parameter("eye_style", float(clampi(int(look.get("eye_style", 0)), 0, 1)))
	_face_mat.set_shader_parameter("eye_glow", 0.55 if look.get("race", "") == "cindral" else 0.12)
	match look.get("race", ""):
		"marmoreal": _face_mat.set_shader_parameter("iris_ring", Color(col(look.get("accent"), Color("e0a93a")), 1.0))
		"fennari": _face_mat.set_shader_parameter("pupil", Vector2(0.14, 0.60)); _face_mat.set_shader_parameter("fang", 1.0)
	for i in n.mesh.get_surface_count(): n.set_surface_override_material(i, _face_mat)
	_ears = body.find_child("Ears", true, false) as MeshInstance3D
	_blink_in = randf_range(1.0, 5.0)

func set_face(face: String) -> void:
	_face_held = face if face in FACES else ""
	_apply_face(true)

func face() -> String:
	return _face_held if _face_held != "" else String(ANIM_FACE.get(current, "neutral"))

func _apply_face(force := false) -> void:
	if _face_mat == null: return
	var f := face()
	if f == _face_now and not force: return
	_face_now = f
	var i := float(FACES.find(f)); var fx: Dictionary = FACE_FX[f]
	_face_mat.set_shader_parameter("eye_cell", i); _face_mat.set_shader_parameter("brow_cell", i); _face_mat.set_shader_parameter("mouth_cell", i)
	_face_mat.set_shader_parameter("iris_scale", fx.get("iris", 1.0)); _face_mat.set_shader_parameter("blush", fx.get("blush", 0.28)); _face_mat.set_shader_parameter("hatch", fx.get("hatch", 0.0))
	_face_mat.set_shader_parameter("sweat", fx.get("sweat", 0.0)); _face_mat.set_shader_parameter("vein", fx.get("vein", 0.0) if _face_held == "angry" else 0.0)
	_face_mat.set_shader_parameter("gaze", fx.get("gaze", Vector2.ZERO) + _gaze)
	_blink_t = -1.0

func _process(dt: float) -> void:
	if _face_mat == null or not is_visible_in_tree(): return
	_apply_face()
	var open := not _face_now in ["blink", "happy", "hurt", "dead"]
	# blink: half, closed, half; now and then a double
	if open:
		if _blink_t < 0.0:
			_blink_in -= dt
			if _blink_in <= 0.0: _blink_t = 0.0; _blink_in = randf_range(2.0, 6.0) if randf() > 0.15 else 0.12
		else:
			_blink_t += dt
			var c := -1.0 if _blink_t < 0.035 else (1.0 if _blink_t < 0.11 else (-1.0 if _blink_t < 0.15 else float(FACES.find(_face_now))))
			_face_mat.set_shader_parameter("eye_cell", c)
			if _blink_t >= 0.15: _blink_t = -1.0
		_gaze_in -= dt
		if _gaze_in <= 0.0:
			_gaze_in = randf_range(0.8, 3.5)
			_gaze = Vector2(randf_range(-0.07, 0.07), randf_range(-0.025, 0.025)) if randf() < 0.6 and not current.begins_with("attack") else Vector2.ZERO
			_face_mat.set_shader_parameter("gaze", FACE_FX[_face_now].get("gaze", Vector2.ZERO) + _gaze)
	if current == "talk":
		var was := int(_talk_t * 9.0); _talk_t += dt
		if int(_talk_t * 9.0) != was:
			var rest := float(FACES.find(_face_now))
			_face_mat.set_shader_parameter("mouth_cell", [10.0, 11.0, 10.0, 11.0, rest, 11.0][randi() % 6] if fmod(_talk_t, 3.2) < 2.5 else rest)
	elif _talk_t > 0.0:
		_talk_t = 0.0; _face_mat.set_shader_parameter("mouth_cell", float(FACES.find(_face_now)))
	if _ears:      # fox ears: -1 droop .. +1 perk, on a spring, with the odd twitch
		_twitch -= dt
		if _twitch < -3.0: _twitch = randf_range(-2.0, 0.12)
		var goal := float(EARS.get(_face_now, 0.0)) + (0.5 if _twitch > 0.0 else 0.0)
		_ear_v += ((goal - _ear) * 160.0 - _ear_v * 14.0) * minf(dt, 0.033); _ear = clampf(_ear + _ear_v * minf(dt, 0.033), -1.1, 1.2)
		var di := _ears.find_blend_shape_by_name("droop"); var pi_ := _ears.find_blend_shape_by_name("perk")
		if di >= 0: _ears.set_blend_shape_value(di, maxf(-_ear, 0.0))
		if pi_ >= 0: _ears.set_blend_shape_value(pi_, maxf(_ear, 0.0))
	# loose hair trails behind the head on a spring
	if _hair_mats.size() == 2:
		var h := skel.global_transform * skel.get_bone_global_pose(skel.find_bone("head")).origin
		if _last_head == Vector3.INF or h.distance_to(_last_head) > 2.0: _last_head = h
		var v := (h - _last_head) / maxf(dt, 0.004); _last_head = h
		var t := Time.get_ticks_msec() * 0.001 + float(get_instance_id() % 97)
		var want := (-v * 0.045).limit_length(0.26) + Vector3(sin(t * 1.3) * 0.010, 0.0, cos(t * 1.7) * 0.008)
		var step := minf(dt, 0.033)
		_sway_v += ((want - _sway) * 95.0 - _sway_v * 11.0) * step
		_sway = (_sway + _sway_v * step).limit_length(0.32)
		_hair_mats[0].set_shader_parameter("sway", _sway); _hair_mats[1].set_shader_parameter("sway", _sway)

func play(anim: String, speed := 1.0, blend := 0.15) -> float:
	if player_anim == null or anim == "": return 0.4
	var full := "c/" + anim
	if not player_anim.has_animation(full): return 0.4
	var loops := anim in LOOPS
	if loops and current == anim:
		player_anim.speed_scale = speed
		return 0.0
	current = anim
	player_anim.speed_scale = speed
	if not loops: player_anim.stop(true)
	player_anim.play(full, blend)
	_apply_face()
	return player_anim.get_animation(full).length / speed

func _placeholder() -> Node3D:
	var m := MeshInstance3D.new()
	var c := CapsuleMesh.new()
	c.radius = 0.32; c.height = 1.8
	m.mesh = c
	m.position.y = 0.9
	var r := Node3D.new()
	r.add_child(m)
	return r
