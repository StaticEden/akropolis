class_name Npc
extends CharacterBody3D
## A person to talk to. nameplate data is read by the HUD through group "npc".

var id := ""
var display_name := ""
var title := ""
var model: CharacterModel
var dead := false
var hostile := false
var height := 1.8
var _yaw := 0.0

func setup(npc_id: String) -> void:
	id = npc_id
	var d: Dictionary = DB.NPCS[id]
	display_name = d["name"]; title = d["title"]
	add_to_group("npc")
	collision_layer = 8; collision_mask = 0
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.4; cap.height = 1.8
	cs.shape = cap; cs.position.y = 0.9
	add_child(cs)
	if d.get("object", false):
		model = null; return
	model = CharacterModel.new()
	add_child(model)
	model.setup(d["look"])
	model.set_equipment(outfit(d))
	model.play(d.get("anim", ["idle", "idle_2", "idle_3"][absi(hash(id)) % 3]))
	_yaw = rotation.y

static func outfit(d: Dictionary) -> Dictionary:
	var eq := {}
	for s in ["head", "body", "hands", "legs", "feet"]:
		if s == "head" and d.get("no_head", false): continue
		var m := "%s_%s" % [d["gear"], s]
		var it: Dictionary = DB.ITEMS[m].duplicate() if DB.ITEMS.has(m) else Game._piece(m, s, Game.COS_DYES.get(d["gear"], ["ffffff", "ffffff"]).map(func(x): return Color(x)))
		if d.has("dye"): it["dye"] = d["dye"]
		eq[s] = it
	if d.has("weapon"): eq["weapon"] = DB.ITEMS[d["weapon"]]
	return eq

func _process(dt: float) -> void:
	var p = Game.player
	if p == null: return
	if DB.NPCS[id].has("hide_until"):
		var show: bool = Game.quest_done(DB.NPCS[id]["hide_until"])
		collision_layer = 8 if show else 0
		if not show: visible = false; return
	if model == null: return
	var near: bool = p.global_position.distance_to(global_position) < 5.0 and not String(DB.NPCS[id].get("anim", "")).begins_with("sit")
	var want := _yaw
	if near:
		var v: Vector3 = p.global_position - global_position
		want = atan2(v.x, v.z)
	rotation.y = lerp_angle(rotation.y, want, 1.0 - exp(-5.0 * dt))
	visible = p.global_position.distance_to(global_position) < 140.0

func marker() -> String:
	return Game.npc_marker(id)

func interact() -> void:
	if model == null: Game.talk(id); return
	if DB.NPCS[id].get("anim", "") == "": model.play("talk")
	Game.talk(id)
	await Game.dialogue_closed
	model.play(DB.NPCS[id].get("anim", "idle"))
