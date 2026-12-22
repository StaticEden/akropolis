class_name Citizen
extends CharacterBody3D
## Townspeople. They stroll, stop, chat, and comment when you pass. No quests, just life.

const LINES := {"akropolis": ["I heard the statue up north is angry again.", "Is that a boombox? At this hour?", "My cousin is a column. Load-bearing. We are very proud.", "Three olives for a gold piece! In this economy!", "Somebody should do something about the crabs. Not me. Somebody.", "Do you smell grilling?", "The wizard owes me money. The wizard says I owe him shadows.", "Nice weather for heroism.", "I only came out for bread. That was Tuesday.", "Kassandros told me he let you win.", "They say the sky has a hole in it. Drafty, I bet.", "Love the outfit. Did it hurt?", "The intern saved us again. She looked tired.", "I am not lost. I am browsing."],
	"skylands": ["Mind the edge. And the other edge.", "I dropped a sandwich last week. Hope someone enjoyed it.", "Hear the bells? That is the sound of not falling.", "My island drifted. The commute is terrible now.", "Aello used to sing at my birthday.", "Tourists always look down. Then they sit down.", "The clouds were very polite about my hat."]}
const SETS := ["cafe", "yukata", "ragged", "grove", "hype", "royal", "techwear"]
var center := Vector3.ZERO
var roam := 16.0
var model: CharacterModel
var _goal := Vector3.ZERO
var _wait := 0.0
var _stuck := 0.0
var _bubble: Label3D
var _quiet := 0.0
var _speed := 1.5
var _yaw := 0.0

static func spawn_crowd(map_id: String, parent: Node) -> void:
	var spots: Array = {"akropolis": [[Vector3(0, 0, 14), 17.0, 9]], "skylands": []}.get(map_id, [])
	if map_id == "skylands":
		for n in parent.get_tree().get_nodes_in_group("npc"): if n.id == "elder_nimbus": spots = [[n.global_position, 11.0, 5]]
	var rng := RandomNumberGenerator.new(); rng.seed = 77
	for s in spots:
		for i in int(s[2]):
			var c := Citizen.new()
			c.center = s[0]; c.roam = s[1]
			parent.add_child(c)
			var a := TAU * i / float(s[2])
			c.global_position = c._ground(s[0] + Vector3(cos(a), 0, sin(a)) * s[1] * rng.randf_range(0.5, 0.95))
			c._build(rng, i)

func _ground(p: Vector3) -> Vector3:
	p.y = Game.world.ground_height(p.x, p.z) + 0.1
	return p

func _build(rng: RandomNumberGenerator, i: int) -> void:
	collision_layer = 0; collision_mask = 1
	floor_snap_length = 0.5
	var cs := CollisionShape3D.new(); var cap := CapsuleShape3D.new(); cap.radius = 0.35; cap.height = 1.7; cs.shape = cap; cs.position.y = 0.85; add_child(cs)
	model = CharacterModel.new(); add_child(model)
	var race: String = DB.RACES.keys()[i % 4]
	var hues := ["3a2a20", "f2c14e", "e0559a", "4a7fe0", "e8e4f0", "c8402f", "5fc7a8", "8a55d8", "ff8a4c"]
	model.setup({"race": race, "hair": rng.randi_range(1, 12), "eye_style": rng.randi_range(0, 1), "build": rng.randf_range(0.0, 0.7), "height": rng.randf_range(0.93, 1.06), "skin": DB.RACES[race]["skin"][rng.randi() % 6], "hair_color": hues[(i * 4 + 1) % 9], "eye_color": hues[(i * 2 + 3) % 9], "accent": "e0b040"})
	var st: String = SETS[i % SETS.size()]
	if not ResourceLoader.exists("res://assets/models/gear/%s_body.glb" % st): st = "grove"
	var tone := [Color("f4f1ea"), Color("2a72d4"), Color("e8743b"), Color("6d8a3a"), Color("ff8fb8"), Color("1fa79a"), Color("ffd23f")]
	model.set_equipment(Npc.outfit({"gear": st, "no_head": true, "dye": [tone[(i * 3 + 2) % 7], tone[(i * 5) % 7]]}))
	_speed = rng.randf_range(1.2, 1.9)
	_wait = rng.randf() * 6.0
	_yaw = rng.randf() * TAU
	_goal = global_position
	_bubble = Label3D.new(); _bubble.billboard = BaseMaterial3D.BILLBOARD_ENABLED; _bubble.position.y = 2.25; _bubble.font_size = 44; _bubble.pixel_size = 0.0042; _bubble.outline_size = 14
	_bubble.modulate = Color("fff8ea"); _bubble.outline_modulate = Color("241a38"); _bubble.width = 620; _bubble.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _bubble.visible = false
	if ResourceLoader.exists("res://assets/fonts/AlegreyaSans-700.ttf"): _bubble.font = load("res://assets/fonts/AlegreyaSans-700.ttf")
	add_child(_bubble)

func _physics_process(dt: float) -> void:
	var p = Game.player
	if p == null or model == null: return
	var d: float = p.global_position.distance_to(global_position)
	visible = d < 90.0
	if not visible: return
	_quiet -= dt
	if d < 3.2 and _quiet <= 0.0 and not Game.any_ui_open():
		_quiet = 22.0; _wait = 4.0
		var ls: Array = LINES.get(Game.map_id, LINES["akropolis"])
		_bubble.text = ls.pick_random(); _bubble.visible = true
		model.play("talk")
	if _bubble.visible and _quiet < 17.5: _bubble.visible = false
	var v := _goal - global_position; v.y = 0.0
	if _wait > 0.0:
		_wait -= dt
		velocity = Vector3(0, velocity.y - 12.0 * dt, 0)
		if _bubble.visible: _yaw = atan2(p.global_position.x - global_position.x, p.global_position.z - global_position.z)
		elif model.current != "idle" and model.current != "wave": model.play("idle")
		if _wait <= 0.0:
			var a := randf() * TAU
			_goal = _ground(center + Vector3(cos(a), 0, sin(a)) * roam * sqrt(randf())); _stuck = 0.0
	elif v.length() < 0.7 or _stuck > 1.2: _wait = randf_range(3.0, 11.0)
	else:
		var dir := v.normalized()
		_yaw = atan2(dir.x, dir.z)
		velocity.x = dir.x * _speed; velocity.z = dir.z * _speed; velocity.y -= 12.0 * dt
		if get_real_velocity().length() < _speed * 0.4: _stuck += dt
		model.play("walk", _speed / 1.5)
	model.rotation.y = lerp_angle(model.rotation.y, _yaw, 1.0 - exp(-7.0 * dt))
	move_and_slide()
