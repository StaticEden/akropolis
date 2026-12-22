class_name MapWindow
extends GameWindow
## Map of the country you are in, with the list of Aetherstones everywhere.

const MAP_TITLES := {"akropolis": "Akropolis", "skylands": "The Hesperid Skylands", "eclipse_palace": "The Eclipse Palace"}

var _view: MapView
var _list: VBoxContainer


func _init() -> void:
	super("map", "Map", Vector2(1130, 0), Vector2(0.5, 0.36))


func build() -> void:
	var row := Ui.hbox(14)
	body.add_child(row)
	var p := Ui.panel("well", 3, 3)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(p)
	_view = MapView.new()
	_view.custom_minimum_size = Vector2(860, 420)
	p.add_child(_view)
	_list = Ui.vbox(4)
	_list.custom_minimum_size.x = 226
	row.add_child(_list)


func refresh() -> void:
	Ui.clear(_list)
	title = MAP_TITLES.get(Game.map_id, "Map")
	var ar := MapBaker.rect.size
	var wide := maxf(ar.x, ar.y) / maxf(1.0, minf(ar.x, ar.y)) if MapView.sideways() else ar.x / maxf(1.0, ar.y)
	_view.custom_minimum_size.y = clampf(860.0 / wide, 380.0, 580.0)
	_view.queue_redraw()
	_list.add_child(Ui.section("Aetherstones"))
	var found: Array = Game.stones
	var pl: Object = Game.player
	var fight: bool = is_instance_valid(pl) and pl.has_method("in_combat") and pl.in_combat()
	for m in Game.MAPS:
		var here: Array = Game.STONES.keys().filter(func(k: String) -> bool: return Game.STONES[k][0] == m)
		# other countries only show up once one of their stones is known
		if m != Game.map_id and not here.any(func(k: String) -> bool: return k in found):
			continue
		_list.add_child(Ui.label(MAP_TITLES.get(m, m), Ui.S_SMALL, Ui.GOLD if m == Game.map_id else Ui.MUTED, 500))
		for s in here:
			var on: bool = s in found
			var b := RowPick.new(false, func() -> void:
				if Game.teleport(s):
					close(), Vector2(8, 4))
			b.enabled = on and not fight
			var ic := Icons.rect("aetherstone", 26)
			ic.modulate = Color.WHITE if on else Color(0.4, 0.42, 0.45)
			b.row.add_child(ic)
			b.row.add_child(Ui.ellipsis(Ui.label(String(Game.STONES[s][1]) if on else "Undiscovered", Ui.S_BODY, Ui.IVORY if on else Ui.FAINT)))
			_list.add_child(b)
	_list.add_child(Ui.wrap(Ui.label("You cannot travel during a fight." if fight else "Touch an Aetherstone once and you can return to it from anywhere.", Ui.S_SMALL, Ui.BAD if fight else Ui.MUTED), 220))
	_list.add_child(Ui.spacer())
	for k: Array in [["main", "Main quest"], ["available", "New quest"], ["ready", "Turn in"], ["active", "In progress"]]:
		var h := Ui.hbox(8)
		h.add_child(Icons.rect("mark_" + k[0], 20))
		h.add_child(Ui.label(k[1], Ui.S_SMALL, Ui.MUTED))
		_list.add_child(h)


class MapView extends Control:
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		size_flags_vertical = SIZE_EXPAND_FILL
		clip_contents = true
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	func _process(_dt: float) -> void:
		if is_visible_in_tree() and Engine.get_process_frames() % 6 == 0:
			queue_redraw()

	## Long countries lie on their side (north left, east up); the others stand north up.
	static func sideways() -> bool:
		return MapBaker.rect.size.y > MapBaker.rect.size.x * 1.35

	func to_map(p: Vector3) -> Vector2:
		var uv := MapBaker.to_uv(p)
		var r := _area()
		return r.position + (Vector2(uv.y, 1.0 - uv.x) if sideways() else uv) * r.size

	func _area() -> Rect2:
		var sz := Vector2(MapBaker.rect.size.y, MapBaker.rect.size.x) if sideways() else MapBaker.rect.size
		var k := minf(size.x / sz.x, size.y / sz.y)
		return Rect2((size - sz * k) * 0.5, sz * k)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), MapBaker.sea())
		var r := _area()
		var side := sideways()
		if MapBaker.texture:
			draw_colored_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), Color.WHITE,
				PackedVector2Array([Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(0, 0)]) if side else PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]), MapBaker.texture)
		for i in 14: # old paper darkens at the rim
			draw_rect(Rect2(Vector2(i, i) * 2.0, size - Vector2(i, i) * 4.0), Color(0.16, 0.10, 0.05, 0.10 * (1.0 - i / 14.0)), false, 2.0)
		if Game.map_id == "akropolis":
			for z: Array in [["Akropolis", 0.0], ["Southern Groves", 270.0], ["Northern Pass", -215.0], ["Unfinished Yard", -400.0]]:
				var x := to_map(Vector3(0, 0, z[1])).x
				var w := Ui.width(z[0], 21, 400, true)
				Ui.text(self, Vector2(clampf(x, w * 0.5 + 12, size.x - w * 0.5 - 12), 32 if z[1] != -215.0 else 56), z[0], 21, Color("f6ecd0"), 400, 0, true, 1.3)
		for s: Node3D in get_tree().get_nodes_in_group("aetherstone"):
			var id := String(s.get_meta("stone_id", ""))
			var on: bool = id in Game.stones
			var c2 := to_map(s.global_position)
			Icons.draw(self, "aetherstone", Rect2(c2 - Vector2(14, 14), Vector2(28, 28)), Color.WHITE if on else Color(0.45, 0.45, 0.5))
			Ui.patch(self, "slot_over", Rect2(c2 - Vector2(14, 14), Vector2(28, 28)))
			if on:
				Ui.text(self, c2 + Vector2(0, 30), String(Game.STONES.get(id, ["", ""])[1]), 14, Ui.IVORY, 500, 0)
		var q2 := QuestGuide.current()
		if q2 != "" and Game.quest_state(q2) == "active":
			var g := QuestGuide.goal(q2)
			if not g.is_empty():
				var gp := to_map(g.pos)
				draw_circle(gp, 20, Color("e8b84a", 0.22), true, -1.0, true)
				draw_arc(gp, 20, 0, TAU, 40, Color("f0cd78"), 1.6, true)
		for n: Node3D in get_tree().get_nodes_in_group("npc"):
			var mk: String = Game.npc_marker(n.id)
			if mk != "":
				Plates.marker(self, to_map(n.global_position), mk, 0.7)
		for m: Dictionary in Soc.party():
			if is_instance_valid(m.get("node")) and m.node != Game.player:
				var c4 := to_map(m.node.global_position)
				draw_circle(c4, 5.5, Color(Ui.INK, 0.8), true, -1, true)
				draw_circle(c4, 4, Color("7fe0f2"), true, -1, true)
		var pl: Node3D = Game.player
		if is_instance_valid(pl):
			var c3 := to_map(pl.global_position)
			var a := float(pl.facing)
			var fd := Vector2(cos(a), -sin(a)) if side else Vector2(sin(a), cos(a))
			var fn := fd.orthogonal()
			draw_colored_polygon(PackedVector2Array([c3 + fd * 15, c3 - fd * 10 + fn * 10, c3 - fd * 5, c3 - fd * 10 - fn * 10]), Color(Ui.INK, 0.9))
			draw_colored_polygon(PackedVector2Array([c3 + fd * 11.5, c3 - fd * 7.5 + fn * 7, c3 - fd * 3.5, c3 - fd * 7.5 - fn * 7]), Color("9be8ff"))
		var nb := Vector2(34, size.y - 34)
		var nd := Vector2(-1, 0) if side else Vector2(0, -1)
		draw_texture_rect(Ui.tex("round_btn"), Rect2(nb - Vector2(21, 21), Vector2(42, 42)), false)
		draw_colored_polygon(PackedVector2Array([nb + nd * 27, nb + nd * 16 + nd.orthogonal() * 6, nb + nd * 16 - nd.orthogonal() * 6]), Color("e07a5a"))
		Ui.text(self, nb + Vector2(0, 6), "N", 17, Ui.GOLD, 400, 0, true)
