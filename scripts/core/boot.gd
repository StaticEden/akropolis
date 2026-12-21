extends Node
## Mounts title, creation and the world. No gameplay here.
var _screen: Node
var _hud: Node

func _ready() -> void:
	Game.world_requested.connect(_enter_world)
	Game.title_requested.connect(show_title)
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
	var cr := ColorRect.new(); cr.color = Color("0d1018"); cr.set_anchors_preset(Control.PRESET_FULL_RECT)
	var lb := Label.new(); lb.text = "Entering Akropolis..."; lb.set_anchors_preset(Control.PRESET_FULL_RECT)
	lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lb.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lb.add_theme_font_size_override("font_size", 40); lb.add_theme_color_override("font_color", Color("e9dfc8"))
	if ResourceLoader.exists("res://assets/fonts/Cinzel-500.ttf"): lb.add_theme_font_override("font", load("res://assets/fonts/Cinzel-500.ttf"))
	load_layer.add_child(cr); load_layer.add_child(lb); add_child(load_layer)
	if _screen: _screen.queue_free(); _screen = null
	await get_tree().process_frame
	await get_tree().process_frame
	var w: Node = (load("res://scenes/world.tscn") as PackedScene).instantiate()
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
	var p := Player.new()
	var sp: Node3D = get_tree().get_first_node_in_group("player_spawn")
	Game.player = p
	w.add_child(p)
	var pos = Game.char.get("pos")
	p.global_position = Vector3(pos[0], pos[1] + 0.3, pos[2]) if pos is Array and pos.size() == 3 else sp.global_position + Vector3.UP * 0.2
	p.facing = sp.global_rotation.y; p.cam_yaw = p.facing + PI
	p.warp(p.global_position)
	if ResourceLoader.exists("res://scenes/ui/hud.tscn"):
		_hud = (load("res://scenes/ui/hud.tscn") as PackedScene).instantiate()
		add_child(_hud)
	Game.save_settings()
	Game.quests_changed.emit(); Game.stats_changed.emit(); Game.inventory_changed.emit()
	await get_tree().process_frame
	load_layer.queue_free()
