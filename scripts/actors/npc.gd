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
	model = CharacterModel.new()
	add_child(model)
	model.setup(d["look"])
	var eq := {}
	for s in ["head", "body", "hands", "legs", "feet"]:
		if s == "head" and d.get("no_head", false): continue
		var it: Dictionary = DB.ITEMS["%s_%s" % [d["gear"], s]].duplicate()
		if d.has("dye"): it["dye"] = d["dye"]
		eq[s] = it
	model.set_equipment(eq)
	model.play(d.get("anim", "idle"))
	_yaw = rotation.y

func _process(dt: float) -> void:
	var p = Game.player
	if p == null: return
	var near: bool = p.global_position.distance_to(global_position) < 5.0 and DB.NPCS[id].get("anim", "") != "sit"
	var want := _yaw
	if near:
		var v: Vector3 = p.global_position - global_position
		want = atan2(v.x, v.z)
	rotation.y = lerp_angle(rotation.y, want, 1.0 - exp(-5.0 * dt))
	visible = p.global_position.distance_to(global_position) < 140.0

func marker() -> String:
	return Game.npc_marker(id)

func interact() -> void:
	if DB.NPCS[id].get("anim", "") == "": model.play("talk")
	Game.talk(id)
	await Game.dialogue_closed
	model.play(DB.NPCS[id].get("anim", "idle"))
