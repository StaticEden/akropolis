class_name CharacterModel
extends Node3D
## Builds a character from race + gear glbs that share one skeleton. Tolerates missing files.

const DIR := "res://assets/models/"
const HIDES := {"body": ["Torso", "Arms"], "hands": ["Hands"], "legs": ["Legs"], "feet": ["Feet"]}
const LOOPS := ["idle", "walk", "run", "combat_idle", "combat_run", "cast_loop", "fall", "sit", "talk", "twitch_idle", "dance_1", "dance_2", "dance_3", "dance_4", "dance_5", "dance_6"]
const BACK_WEAPONS := []

static var _anim_lib: AnimationLibrary = null
var look: Dictionary = {}
var body: Node3D
var skel: Skeleton3D
var player_anim: AnimationPlayer
var gear_nodes := {}      # slot -> Array[Node]
var weapon_node: Node3D
var current := ""
var _hidden := {}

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
	gear_nodes.clear(); weapon_node = null; current = ""; _hidden.clear()
	var ps := _scene(DIR + "characters/race_%s.glb" % d.get("race", "akropolitan"))
	if ps == null: ps = _scene(DIR + "characters/race_akropolitan.glb")
	if ps == null:
		body = _placeholder(); add_child(body); return
	body = ps.instantiate()
	add_child(body)
	scale = Vector3.ONE * float(d.get("height", 1.0))
	skel = find_type(body, "Skeleton3D")
	player_anim = find_type(body, "AnimationPlayer")
	if player_anim == null:
		player_anim = AnimationPlayer.new()
		body.add_child(player_anim)
	player_anim.root_node = player_anim.get_path_to(body)
	_load_anims()
	if _anim_lib and not player_anim.has_animation_library("c"): player_anim.add_animation_library("c", _anim_lib)
	_paint(body, {"Skin": col(d.get("skin")), "Hair": col(d.get("hair_color")), "Eyes": col(d.get("eye_color")), "Accent": col(d.get("accent"))})
	_set_build(body)
	_refresh_visibility()
	play("idle")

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
			if not p.contains(":"): a.remove_track(i); continue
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
				if colors.has(key):
					m = m.duplicate()
					m.albedo_color = colors[key]
					if key == "Accent" and look.get("race", "") == "cindral" or key == "Glow":
						m.emission_enabled = true
						m.emission = colors[key]
						m.emission_energy_multiplier = 1.6
					n.set_surface_override_material(i, m)
	for c in n.get_children(): _paint(c, colors)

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
		var ps := _scene(DIR + "gear/%s.glb" % it["model"])
		if ps == null: continue
		var inst := ps.instantiate()
		var got := []
		for m in inst.find_children("*", "MeshInstance3D", true, false):
			m.get_parent().remove_child(m)
			m.owner = null
			skel.add_child(m)
			m.skeleton = NodePath("..")
			got.append(m)
		inst.queue_free()
		var dye: Array = it.get("dye", [Color.WHITE, Color.WHITE])
		var glow: Color = DB.RARITY_COLORS[it.get("rarity", 0)]
		for m in got:
			_paint(m, {"Skin": col(look.get("skin")), "Primary": col(dye[0]), "Secondary": col(dye[1]), "Accent": col(look.get("accent")), "Glow": glow})
			_set_build(m)
		gear_nodes[s] = got
		if HIDES.has(s):
			for h in HIDES[s]: _hidden[h] = true
		if s == "head" and not it.get("keep_hair", false): _hidden["hair"] = true
	if not items.has("weapon"): _set_weapon({})
	_refresh_visibility()

func _set_weapon(it: Dictionary) -> void:
	if weapon_node: weapon_node.queue_free(); weapon_node = null
	if it.is_empty() or skel == null: return
	var ps := _scene(DIR + "weapons/%s.glb" % it["model"])
	var b := skel.find_bone("weapon_R")
	if ps == null or b < 0: return
	var at := BoneAttachment3D.new()
	skel.add_child(at)
	at.bone_name = "weapon_R"
	at.add_child(ps.instantiate())
	weapon_node = at

func _refresh_visibility() -> void:
	if body == null: return
	var hair := "Hair_%d" % int(look.get("hair", 1))
	for m in body.find_children("*", "MeshInstance3D", true, false):
		var n := String(m.name)
		if gear_nodes.values().any(func(a): return m in a): continue
		if n.begins_with("Hair_"): m.visible = n == hair and not _hidden.has("hair")
		else: m.visible = not _hidden.has(n)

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
