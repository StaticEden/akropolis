extends Node
## Mounts title, creation and the world. No gameplay here.
var _screen: Node
var _hud: Node
var _entry := ""

func _ready() -> void:
	Game.world_requested.connect(_enter_world)
	Game.title_requested.connect(show_title)
	Game.travel_requested.connect(func(m, e): Game.map_id = m; _entry = e; _enter_world())
	Game.quests_changed.connect(_ensure_duel)
	Game.hud_visible.connect(func(on): if _hud: _hud.visible = on)
	if not OS.get_cmdline_user_args().has("--playtest"): show_title.call_deferred()

func _swap(path: String) -> void:
	if _screen: _screen.queue_free(); _screen = null
	if ResourceLoader.exists(path):
		_screen = (load(path) as PackedScene).instantiate()
		add_child(_screen)
		if _screen.has_signal("new_game"): _screen.connect("new_game", show_creation)
		if _screen.has_signal("back"): _screen.connect("back", show_title)

func show_title() -> void:
	_clear_world()
	_swap("res://scenes/ui/title.tscn")
	Sfx.music("title")

func show_creation() -> void:
	_swap("res://scenes/ui/creation.tscn")

func _clear_world() -> void:
	get_tree().paused = false
	if _hud: _hud.queue_free(); _hud = null
	if Game.player: Game.player.queue_free(); Game.player = null
	if Game.world: Game.world.queue_free(); Game.world = null
	Game.zone = ""

func _enter_world() -> void:
	_clear_world()
	var load_layer := CanvasLayer.new(); load_layer.layer = 100
	var cr := ColorRect.new(); cr.color = Color("0b0c0f"); cr.set_anchors_preset(Control.PRESET_FULL_RECT)
	var lb := Label.new(); lb.text = {"akropolis": "Akropolis", "skylands": "The Hesperid Skylands", "eclipse_palace": "The Eclipse Palace"}.get(Game.map_id, ""); lb.set_anchors_preset(Control.PRESET_FULL_RECT)
	lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lb.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lb.add_theme_font_size_override("font_size", 40); lb.add_theme_color_override("font_color", Color("e9dfc8"))
	if ResourceLoader.exists("res://assets/fonts/MarcellusSC-400.ttf"): lb.add_theme_font_override("font", load("res://assets/fonts/MarcellusSC-400.ttf"))
	load_layer.add_child(cr); load_layer.add_child(lb); add_child(load_layer)
	if _screen: _screen.queue_free(); _screen = null
	await get_tree().process_frame
	await get_tree().process_frame
	var w: Node = (load(Game.MAPS[Game.map_id]) as PackedScene).instantiate()
	add_child(w)
	Game.world = w
	await get_tree().process_frame
	for n in get_tree().get_nodes_in_group("npc_spawn"):
		var npc := Npc.new()
		w.add_child(npc)
		npc.global_transform = Transform3D(Basis(Vector3.UP, n.global_rotation.y), n.global_position)
		npc.setup(n.get_meta("npc_id"))
	for n in get_tree().get_nodes_in_group("monster_spawn"):
		var c: int = n.get_meta("count")
		var r: float = n.get_meta("radius")
		for i in c:
			var m := Monster.new()
			w.add_child(m)
			var a := TAU * i / maxf(1, c) + randf() * 0.5
			var q: Vector3 = n.global_position + (Vector3(cos(a), 0, sin(a)) * r * randf_range(0.3, 0.8) if c > 1 else Vector3.ZERO)
			q.y = w.ground_height(q.x, q.z) + 0.3
			m.global_position = q
			m.setup(n.get_meta("monster_id"), int(n.get_meta("level")), q, r)
	for n in get_tree().get_nodes_in_group("object_spawn"):
		var c: int = n.get_meta("count", 1)
		for i in c:
			var a := TAU * i / c + 0.7
			var q: Vector3 = n.global_position + (Vector3(cos(a), 0, sin(a)) * float(n.get_meta("radius", 0.0)) if c > 1 else Vector3.ZERO)
			if c > 1: q.y = w.ground_height(q.x, q.z)
			Pickup.make("object", n.get_meta("object_id"), q, w, {"yaw": n.global_rotation.y})
	for n in get_tree().get_nodes_in_group("chest_spawn"): Pickup.make("chest", str(n.get_meta("chest_id")), n.global_position, w, {"tier": int(n.get_meta("tier", 0)), "yaw": n.global_rotation.y})
	for n in get_tree().get_nodes_in_group("portal"): Pickup.make("portal", n.get_meta("to_map"), n.global_position, w, {"entry": str(n.get_meta("to_marker", ""))})
	var p := Player.new()
	var sp: Node3D = get_tree().get_first_node_in_group("player_spawn")
	Game.player = p
	w.add_child(p)
	var pos = Game.char.get("pos")
	p.global_position = Vector3(pos[0], pos[1] + 0.3, pos[2]) if pos is Array and pos.size() == 3 else sp.global_position + Vector3.UP * 0.2
	p.facing = sp.global_rotation.y
	if _entry.begins_with("stone:"):
		for n in get_tree().get_nodes_in_group("aetherstone"): if n.get_meta("stone_id") == _entry.substr(6): p.global_position = n.global_position + n.global_basis.z.normalized() * 3.5
	elif _entry != "":
		for n in get_tree().get_nodes_in_group("map_entry"): if n.get_meta("entry_id") == _entry: p.global_position = n.global_position; p.facing = n.global_rotation.y
	_entry = ""
	p.cam_yaw = p.facing + PI
	p.warp(p.global_position)
	if ResourceLoader.exists("res://scenes/ui/hud.tscn"):
		_hud = (load("res://scenes/ui/hud.tscn") as PackedScene).instantiate()
		add_child(_hud)
	var pet := Pet.new(); w.add_child(pet)
	Citizen.spawn_crowd(Game.map_id, w)
	var lm := Timer.new(); lm.wait_time = 0.4; lm.autostart = true; lm.timeout.connect(_landmarks); w.add_child(lm)
	Game.save_settings()
	if w.has_signal("player_fell"): w.connect("player_fell", func(_s): Game.stat("falls"); Fx.poof(Game.player.global_position + Vector3.UP, Color.WHITE); Game.log_line.emit("The clouds put you back. Politely.", "info"))
	Game.map_changed.emit(Game.map_id)
	_ensure_duel()
	Game.quests_changed.emit(); Game.stats_changed.emit(); Game.inventory_changed.emit()
	await get_tree().process_frame
	load_layer.queue_free()

func _landmarks() -> void:
	var p = Game.player
	if p == null: return
	for n in get_tree().get_nodes_in_group("landmark"):
		if p.global_position.distance_to(n.global_position) < float(n.get_meta("radius", 6.0)) and Game.wants("reach", n.get_meta("landmark_id")):
			Game.progress("reach", n.get_meta("landmark_id"))

## Quests with a duel put the opponent next to the quest giver until the fight is won.
func _ensure_duel() -> void:
	if Game.world == null or Game.player == null: return
	for q in Game.char["quests"]:
		var d: Dictionary = DB.QUESTS[q]
		if not d.has("spawn") or Game.char["quests"][q]["done"] or Game.quest_ready(q): continue
		if get_tree().get_nodes_in_group("monster").any(func(m): return m.id == d["spawn"]): continue
		for n in get_tree().get_nodes_in_group("npc"):
			if n.id == d["giver"]:
				var at: Vector3 = n.global_position + n.global_basis.z.normalized() * 6.0
				at.y = Game.world.ground_height(at.x, at.z) + 0.2
				var m := Monster.new(); Game.world.add_child(m); m.global_position = at
				m.setup(d["spawn"], d["level"], at, 4.0)
				Game.log_line.emit(m.display_name + " draws his sword.", "quest")
