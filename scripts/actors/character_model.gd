class_name CharacterModel
extends Node3D
## Builds a person: body (male or female) + face + hair + race features + gear, all on one skeleton per sex. Tolerates missing files.
## look: race, sex ("m"/"f"), build 0..1, height, face 1..6, skin, hair 1..16, hair_color, hair_tip (optional), eye_color, mark 0..8, accent.
## set_face(name) holds an expression, set_face("") returns to automatic. Blinking, glances and the talking mouth run by themselves.

const DIR := "res://assets/models/"
const TEX := "res://assets/textures/"
const COS_GLOW := {"cat_ears": Color("9fd0ff"), "headphones": Color("ffb35c"), "crown_tiny": Color("c8283a"), "horns_neon": Color("ff5a1c"), "halo_gold": Color("ffd890"), "wings_neon": Color("8a3cff"), "frog_pack": Color("ffb35c"), "wings_feather": Color("8fd0ff"), "wings_paper": Color("ffb35c"), "balloon_bunch": Color("8fd0ff")}
const COS_TONE := {"cape_star": Color("141a2c"), "headphones": Color("2a1712"), "balloon_bunch": Color("a89878")}
const HIDES := {"body": ["Torso", "Arms", "UnderTop"], "hands": ["Hands"], "legs": ["Legs", "Under"], "feet": ["Feet"]}
const TUCK := []
const LOOPS := ["idle", "idle_2", "idle_3", "think", "sit_2", "walk", "run", "combat_idle", "combat_run", "cast_loop", "fall", "sit", "sit_ground", "lean", "talk", "twitch_idle", "glide", "ride", "swim", "dance_1", "dance_2", "dance_3", "dance_4", "dance_5", "dance_6"]
const HAIR_COUNT := 16
const FACE_COUNT := 6
const FACES := ["neutral", "blink", "happy", "angry", "surprised", "sad", "smug", "hurt", "dead", "focused"]
const FACE_SHAPES := {"neutral": {"smile": 0.14, "browup": 0.12}, "blink": {"blink": 1.0}, "happy": {"smile": 0.85, "squint": 0.22, "browup": 0.15}, "angry": {"browdown": 0.9, "press": 0.35, "squint": 0.25}, "surprised": {"browup": 0.8, "wide": 0.6, "open": 0.28},
	"sad": {"browsad": 0.9, "frown": 0.5}, "smug": {"smile": 0.45, "squint": 0.35, "browup": 0.2}, "hurt": {"browdown": 0.7, "squint": 0.8, "snarl": 0.6}, "dead": {"blink": 1.0, "open": 0.12}, "focused": {"browdown": 0.45, "squint": 0.22}}
const ANIM_FACE := {"hit": "hurt", "die": "dead", "attack_1": "angry", "attack_2": "angry", "attack_3": "angry", "iaijutsu": "focused", "combat_idle": "focused", "combat_run": "focused", "cast_loop": "focused", "cast_release": "angry", "ultimate": "focused", "shield_bash": "angry",
	"cheer": "happy", "victory": "happy", "wave": "happy", "sparkle_cast": "focused", "transform": "focused", "dance_1": "happy", "dance_2": "smug", "dance_3": "smug", "dance_4": "happy", "dance_5": "happy", "dance_6": "smug", "air_spin": "focused", "dash": "focused"}
const RACE_ID := {"akropolitan": 0.0, "fennari": 0.0, "marmoreal": 1.0, "cindral": 2.0}
const SKIN := preload("res://shaders/char_skin.gdshader")
const EYE := preload("res://shaders/char_eye.gdshader")
const HAIR := preload("res://shaders/char_hair.gdshader")

static var _anim_lib := {}
var look: Dictionary = {}
var sex := "m"
var body: Node3D
var skel: Skeleton3D
var player_anim: AnimationPlayer
var gear_nodes := {}      # slot -> Array[Node]
var hair_nodes: Array = []
var weapon_node: Node3D
var current := ""
var cosmetics := {}
var simple := false       # crowd members: no glances, no secondary motion
var _cos_nodes := {}
var _hidden := {}
var _face_meshes: Array[MeshInstance3D] = []
var _shape := {}          # expression shape -> value now
var _eye_mat: ShaderMaterial
var _skin_mat: ShaderMaterial
var _face_held := ""
var _face_now := "-"
var _blink_in := 2.5
var _blink_t := -1.0
var _gaze := Vector2.ZERO
var _gaze_to := Vector2.ZERO
var _gaze_in := 1.5
var _talk_t := 0.0
var _springs: SpringBoneSimulator3D

static func _scene(path: String) -> PackedScene:
	return load(path) as PackedScene if ResourceLoader.exists(path) else null

static func _tex(path: String) -> Texture2D:
	return load(TEX + path) as Texture2D if ResourceLoader.exists(TEX + path) else null

static func col(v, def := Color.WHITE) -> Color:
	return v if v is Color else (Color(String(v)) if v != null else def)

static func find_type(n: Node, t: String) -> Node:
	if n.is_class(t): return n
	for c in n.get_children():
		var r := find_type(c, t)
		if r: return r
	return null

## file for this body, falling back to a file that fits everybody
func _fit(path: String) -> PackedScene:
	var ps := _scene("%s%s_%s.glb" % [DIR, path, sex])
	return ps if ps else _scene("%s%s.glb" % [DIR, path])

func setup(d: Dictionary) -> void:
	look = d.duplicate()
	sex = "f" if String(d.get("sex", "m")) == "f" else "m"
	for c in get_children():
		remove_child(c); c.queue_free()
	gear_nodes.clear(); hair_nodes.clear(); _cos_nodes.clear(); _face_meshes.clear(); _shape.clear(); weapon_node = null; current = ""; _hidden.clear(); _eye_mat = null; _skin_mat = null; _face_now = "-"; _springs = null
	var ps := _scene(DIR + "characters/body_%s.glb" % sex)
	if ps == null:
		body = _placeholder(); add_child(body); return
	body = ps.instantiate()
	add_child(body)
	scale = Vector3.ONE * float(d.get("height", 1.0))
	skel = find_type(body, "Skeleton3D")
	for m in body.find_children("*", "MeshInstance3D", true, false):
		if m.get_parent() != skel: m.reparent(skel, false); m.skeleton = NodePath("..")
	player_anim = AnimationPlayer.new()
	body.add_child(player_anim)
	player_anim.root_node = player_anim.get_path_to(body)
	_load_anims()
	if _anim_lib.has(sex): player_anim.add_animation_library("c", _anim_lib[sex])
	_make_skin()
	_paint_body()
	_load_extra()
	_load_hair()
	_set_build(body)
	_set_shape("face_%d" % int(look.get("face", 1)), 1.0)
	_refresh_visibility()
	if not cosmetics.is_empty(): set_cosmetics(cosmetics)
	play("idle")
	_apply_face(1.0)

func _load_anims() -> void:
	if _anim_lib.has(sex): return
	var ps := _scene(DIR + "characters/anims_%s.glb" % sex)
	if ps == null: return
	var inst := ps.instantiate()
	var ap: AnimationPlayer = find_type(inst, "AnimationPlayer")
	if ap == null: inst.free(); return
	var dst_path := String(body.get_path_to(skel))
	var lib := AnimationLibrary.new()
	for n in ap.get_animation_list():
		var a: Animation = ap.get_animation(n).duplicate(true)
		for i in range(a.get_track_count() - 1, -1, -1):
			var p := String(a.track_get_path(i))
			if not p.contains(":") or a.track_get_type(i) == Animation.TYPE_SCALE_3D: a.remove_track(i); continue
			a.track_set_path(i, NodePath(dst_path + ":" + p.get_slice(":", 1)))
		var nm := String(n).get_file()
		a.loop_mode = Animation.LOOP_LINEAR if nm in LOOPS else Animation.LOOP_NONE
		lib.add_animation(nm, a)
	_anim_lib[sex] = lib
	inst.free()

func _set_build(n: Node) -> void:
	if n is MeshInstance3D and n.mesh:
		var i: int = n.find_blend_shape_by_name("build")
		if i >= 0: n.set_blend_shape_value(i, float(look.get("build", 0.4)))
	for c in n.get_children(): _set_build(c)

func _make_skin() -> void:
	var race := String(look.get("race", "akropolitan"))
	_skin_mat = ShaderMaterial.new(); _skin_mat.shader = SKIN
	var acc := col(look.get("accent"), Color("e0a93a"))
	for p in [["tex", _tex("skin/skin_%s.jpg" % sex)], ["nrm", _tex("skin/skin_%s_nrm.jpg" % sex)], ["pores", _tex("pbr/hide_nrm.jpg")], ["seams", _tex("skin/seams.jpg")], ["tint", col(look.get("skin"), Color("d9a583"))], ["accent", acc],
			["hair_color", col(look.get("hair_color"), Color("2a1c14"))], ["race", RACE_ID.get(race, 0.0)], ["scalp", 1.0 if int(look.get("hair", 1)) > 0 else 0.35], ["shade", 0.75 if sex == "f" else 0.55], ["lips", 0.62 if sex == "f" else 0.12]]: _skin_mat.set_shader_parameter(p[0], p[1])
	var mk := int(look.get("mark", 0))
	if mk > 0:
		_skin_mat.set_shader_parameter("mark", 1.0); _skin_mat.set_shader_parameter("marks", _tex("skin/mark_%d.png" % mk))
		if look.has("mark_color"): _skin_mat.set_shader_parameter("mark_color", col(look["mark_color"]))
	_eye_mat = ShaderMaterial.new(); _eye_mat.shader = EYE
	_eye_mat.set_shader_parameter("tex", _tex("skin/eye.png")); _eye_mat.set_shader_parameter("iris", col(look.get("eye_color"), Color("6b87a0")))
	_eye_mat.set_shader_parameter("glow", {"cindral": 0.9, "marmoreal": 0.15}.get(race, 0.0)); _eye_mat.set_shader_parameter("slit", 1.0 if race == "fennari" else 0.0)

func _paint_body() -> void:
	for m: MeshInstance3D in skel.find_children("*", "MeshInstance3D", false, false):
		var nm := String(m.name)
		if nm in ["Head", "Eyes", "Lashes", "Brows", "Teeth"]: _face_meshes.append(m)
		match nm:
			"Eyes": m.set_surface_override_material(0, _eye_mat); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Lashes", "Brows":
				var h := _hair_mat(_tex("skin/%s_%s.png" % [nm.to_lower(), sex]), Color(0.02, 0.015, 0.015) if nm == "Lashes" else col(look.get("hair_color"), Color("2a1c14")).darkened(0.35), 0.0, 0.0)
				h.set_shader_parameter("cut", 0.25); h.set_shader_parameter("vc", 0.0); h.set_shader_parameter("shine", 0.2)
				m.set_surface_override_material(0, h); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"Teeth":
				var t := StandardMaterial3D.new(); t.albedo_color = Color(0.72, 0.68, 0.60); t.roughness = 0.25; m.set_surface_override_material(0, t); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false
			"Under", "UnderTop": _paint(m, {"Secondary": Color(0.13, 0.125, 0.13)})
			_: m.set_surface_override_material(0, _skin_mat)

func _paint(n: Node, colors: Dictionary) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(i)
			if m == null: continue
			var key: String = m.resource_name.get_slice(".", 0)
			if key == "Skin": n.set_surface_override_material(i, _skin_mat); continue
			if key.begins_with("Hair"): n.set_surface_override_material(i, _hair_mat(_tex("hair/%s.png" % m.resource_name.get_slice(".", 1)), col(look.get("hair_color")), 1.0, 0.0)); continue
			if key == "FurCard": n.set_surface_override_material(i, _hair_mat(_tex("hair/fur.png"), colors.get("Fur", Color(0.25, 0.2, 0.16)), 1.0, 0.0)); continue
			var tone: Color = colors.get(key, Mats.own_color(m, key))
			n.set_surface_override_material(i, Mats.material(m, key, tone, tone if key == "Glow" else Color.BLACK))
	for c in n.get_children(): _paint(c, colors)

func _hair_mat(tex: Texture2D, tint: Color, strands: float, tip_amount: float, tip := Color.WHITE) -> ShaderMaterial:
	var h := ShaderMaterial.new(); h.shader = HAIR
	h.set_shader_parameter("tex", tex); h.set_shader_parameter("tint", tint); h.set_shader_parameter("tip", tip); h.set_shader_parameter("strands", strands); h.set_shader_parameter("tip_amount", tip_amount)
	return h

## ears, tails, horns
func _load_extra() -> void:
	var ps := _fit("characters/extra_%s" % look.get("race", ""))
	if ps == null: return
	for m in _adopt(ps):
		m.name = "Extra" + String(m.name)
		_paint(m, {"Fur": col(look.get("hair_color"), Color("5a3620")), "Accent": col(look.get("accent"))})
		for i in m.mesh.get_surface_count():
			var src: Material = m.mesh.surface_get_material(i)
			if src and src.resource_name.begins_with("FurCard"): m.set_surface_override_material(i, _hair_mat(_tex("hair/fur.png"), col(look.get("hair_color"), Color("5a3620")), 1.0, 0.85 if look.has("hair_tip") else 0.4, col(look.get("hair_tip"), Color(0.75, 0.70, 0.62))))

## ---- hair
func _load_hair() -> void:
	var id := clampi(int(look.get("hair", 1)), 0, HAIR_COUNT)
	if id == 0 or skel == null: return
	var ps := _fit("characters/hair_%02d" % id)
	if ps == null: return
	var c := col(look.get("hair_color"), Color("2a1c14"))
	var tip := col(look.get("hair_tip"), c.lightened(0.18))
	var ember: bool = look.get("race", "") == "cindral" and not look.has("hair_tip")
	if ember: tip = col(look.get("accent"), Color("ff6a1c"))
	for m in _adopt(ps):
		hair_nodes.append(m)
		for i in m.mesh.get_surface_count():
			var src: Material = m.mesh.surface_get_material(i)
			var nm := src.resource_name if src else "Hair.strand"
			if nm.begins_with("Hair"):
				var h := _hair_mat(_tex("hair/%s.png" % nm.get_slice(".", 1)), c, 1.0, 1.0 if look.has("hair_tip") or ember else 0.45, tip)
				if ember: h.set_shader_parameter("tip_glow", 0.8)
				m.set_surface_override_material(i, h)
			else: m.set_surface_override_material(i, Mats.material(src, nm.get_slice(".", 0), Mats.own_color(src, "")))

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
	_hidden.clear(); _hair_cap(2.0)
	for s in items:
		var it: Dictionary = items[s]
		if it.is_empty(): continue
		if s == "weapon": _set_weapon(it); continue
		var ps := _fit("gear/%s" % it.get("model", ""))
		if ps == null: continue
		var got := _adopt(ps)
		var cs := {}
		var dye: Array = it.get("dye", [])
		if dye.size() > 0 and dye[0] != null: cs["Primary"] = col(dye[0])
		if dye.size() > 1 and dye[1] != null: cs["Secondary"] = col(dye[1])
		var gs := String(it.get("model", "")).get_slice("_", 0)
		if it.get("glow") is Color: cs["Glow"] = it["glow"]
		elif DB.SET_GLOW.has(gs): cs["Glow"] = DB.SET_GLOW[gs]
		for m in got:
			_paint(m, cs)
			_set_build(m)
		gear_nodes[s] = got
		if HIDES.has(s):
			for h in HIDES[s]: _hidden[h] = true
		if s == "head": _hair_cap(0.5 if String(it.get("model", "")).begins_with("shadow") else 2.0)
		if s == "head" and not it.get("keep_hair", false) and not String(it.get("model", "")).begins_with("shadow"): _hidden["hair"] = true
	if not items.has("weapon"): _set_weapon({})
	_refresh_visibility(); _lighten()

## Weapons rest on the back or at the hip and come out for fights. set drawn = true/false.
var drawn := false:
	set(v):
		if v == drawn: return
		drawn = v; _hold()
var _weapon_id := ""
const HIP := ["katana", "wand", "pipe", "mic", "tome"]

func show_weapon(on: bool) -> void:
	if weapon_node: weapon_node.visible = on

func _set_weapon(it: Dictionary) -> void:
	if weapon_node: weapon_node.queue_free(); weapon_node = null
	if it.is_empty() or skel == null: return
	_weapon_id = String(it.get("model", ""))
	var ps := _scene(DIR + "weapons/%s.glb" % _weapon_id)
	if ps == null: return
	var at := BoneAttachment3D.new()
	skel.add_child(at)
	var wm := ps.instantiate()
	Mats.apply(wm, {"Glow": it["glow"]} if it.get("glow") is Color else {})
	at.add_child(wm)
	weapon_node = at
	_hold()

func _hold() -> void:
	if weapon_node == null: return
	var wm := weapon_node.get_child(0) as Node3D
	var kind := _weapon_id.get_slice("_", 0)
	if drawn: weapon_node.bone_name = "weapon_R"; wm.transform = Transform3D.IDENTITY; return
	var hip := kind in HIP
	var bone := "hips" if hip else "chest"
	weapon_node.bone_name = bone
	var rest := skel.get_bone_global_rest(skel.find_bone(bone))
	var o := rest.origin; var dir := Vector3(0.52, -0.85, 0.02); var at := o + Vector3(-0.19, 0.36, -0.185); var front := Vector3(0, 0, -1)
	if kind == "katana": dir = Vector3(0.16, -0.42, -0.89); at = o + Vector3(0.175, 0.055, 0.17); front = Vector3(1, 0, 0.1)
	elif hip: dir = Vector3(-0.10, -0.98, -0.12); at = o + Vector3(-0.185, 0.02, 0.0); front = Vector3(-1, 0, 0)
	elif kind == "boombox": dir = Vector3(0, 1, 0); at = o + Vector3(0, 0.02, -0.26); front = Vector3(0, 0, -1)
	dir = dir.normalized(); front = (front - dir * front.dot(dir)).normalized()
	wm.transform = rest.affine_inverse() * Transform3D(Basis(dir.cross(front), dir, front), at)

## hats cut the hair above their brim
func _hair_cap(v: float) -> void:
	for m in hair_nodes:
		for i in m.mesh.get_surface_count():
			var h: Material = m.get_surface_override_material(i)
			if h is ShaderMaterial and h.shader == HAIR: h.set_shader_parameter("cap", v)

## crowd members: tiny parts vanish at a distance and cast no shadow
func _lighten() -> void:
	if not simple or skel == null: return
	for m: MeshInstance3D in skel.find_children("*", "MeshInstance3D", true, false):
		var nm := String(m.name)
		if nm in ["Eyes", "Lashes", "Brows", "Teeth", "Under", "UnderTop"]: m.visibility_range_end = 20.0
		if nm in ["Hands", "Feet"] or nm.begins_with("Hair") and false or m in gear_nodes.get("hands", []) or m in gear_nodes.get("feet", []): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _refresh_visibility() -> void:
	if body == null or skel == null: return
	var geared := []
	for a in gear_nodes.values(): geared.append_array(a)
	for m in skel.find_children("*", "MeshInstance3D", false, false):
		var nm := String(m.name)
		if m in hair_nodes: m.visible = nm.begins_with("HairUnder") if _hidden.has("hair") else not nm.begins_with("HairUnder")
		elif m in geared or nm == "Teeth": continue
		elif nm.begins_with("ExtraEars"): m.visible = not _hidden.has("ears")
		else: m.visible = not _hidden.has(nm)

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
		var g: Color = COS_GLOW.get(id, Color("8fb8ff"))
		Mats.apply(n, {"Glow": g, "Primary": COS_TONE.get(id, Color(0.05, 0.05, 0.065)), "Secondary": Color(0.16, 0.03, 0.035)})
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
func _set_shape(n: String, v: float) -> void:
	for m in _face_meshes:
		var i := m.find_blend_shape_by_name(n)
		if i >= 0: m.set_blend_shape_value(i, v)

func set_face(face: String) -> void:
	_face_held = face if face in FACES else ""

func face() -> String:
	return _face_held if _face_held != "" else String(ANIM_FACE.get(current, "neutral"))

func _apply_face(k: float) -> void:
	var want: Dictionary = FACE_SHAPES[face()]
	var busy := false
	for n in want: if not _shape.has(n): _shape[n] = 0.0
	for n in _shape.keys():
		var v: float = lerpf(_shape[n], float(want.get(n, 0.0)), k)
		if absf(v - float(want.get(n, 0.0))) < 0.004: v = float(want.get(n, 0.0))
		else: busy = true
		if v != _shape[n] or k >= 1.0: _shape[n] = v; _set_shape(n, v)
		if v == 0.0 and not want.has(n): _shape.erase(n)
	if not busy: _face_now = face()

func _process(dt: float) -> void:
	if _eye_mat == null or not is_visible_in_tree(): return
	if face() != _face_now or current == "talk": _apply_face(1.0 - exp(-dt * 11.0))
	if float(_shape.get("blink", 0.0)) < 0.5:
		if _blink_t < 0.0:
			_blink_in -= dt
			if _blink_in <= 0.0: _blink_t = 0.0; _blink_in = randf_range(2.2, 6.5) if randf() > 0.15 else 0.14
		else:
			_blink_t += dt
			_set_shape("blink", clampf(1.0 - absf(_blink_t - 0.075) / 0.075, 0.0, 1.0))
			if _blink_t >= 0.15: _blink_t = -1.0; _set_shape("blink", float(_shape.get("blink", 0.0)))
	if current == "talk" or _talk_t > 0.0:
		_talk_t += dt
		var open := absf(sin(_talk_t * 9.0) * sin(_talk_t * 3.7 + 0.8)) if current == "talk" else 0.0
		_set_shape("talk", open)
		for m in _face_meshes: if m.name == "Teeth": m.visible = open > 0.15
		if current != "talk": _talk_t = 0.0
	if simple: return
	_gaze_in -= dt
	if _gaze_in <= 0.0: _gaze_in = randf_range(0.8, 3.4); _gaze_to = Vector2(randf_range(-0.9, 0.9), randf_range(-0.35, 0.3)) if randf() < 0.6 else Vector2.ZERO
	if _gaze.distance_squared_to(_gaze_to) > 0.0001: _gaze = _gaze.lerp(_gaze_to, 1.0 - exp(-dt * 26.0)); _eye_mat.set_shader_parameter("gaze", _gaze)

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
	if player_anim and simple == false: _face_now = "-"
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
