class_name MapWindow
extends GameWindow
## Map of the country you are in, with the list of Aetherstones everywhere.

var _view: MapView
var _list: VBoxContainer


func _init() -> void:
	super("map", "Map", Vector2(1360, 680))


func build() -> void:
	var row := UIStyle.hbox(20)
	row.size_flags_vertical = SIZE_EXPAND_FILL
	body.add_child(row)
	var p := UIStyle.panel("well")
	(p.get_theme_stylebox("panel") as LacquerBox).set_margins(4, 4)
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	row.add_child(p)
	_view = MapView.new()
	p.add_child(_view)
	_list = UIStyle.vbox(10)
	_list.custom_minimum_size.x = 290
	row.add_child(_list)


func refresh() -> void:
	UIStyle.clear(_list)
	_list.add_child(UIStyle.section("Aetherstones"))
	_title.text = MAP_TITLES.get(Game.map_id, "Map")
	var found: Array = Game.stones
	var pl: Object = Game.player
	var fight: bool = is_instance_valid(pl) and pl.has_method("in_combat") and pl.in_combat()
	var maps := []
	for m in Game.MAPS:
		var here: Array = Game.STONES.keys().filter(func(k: String) -> bool: return Game.STONES[k][0] == m)
		# other countries only show up once one of their stones is known
		if m == Game.map_id or here.any(func(k: String) -> bool: return k in found):
			maps.append([m, here])
	for e: Array in maps:
		_list.add_child(UIStyle.label(MAP_TITLES.get(e[0], e[0]), UIStyle.S_SMALL, UIStyle.CORAL.lightened(0.2) if e[0] == Game.map_id else UIStyle.MUTED, 700, true))
		for s in e[1]:
			_list.add_child(_stone(s, s in found, fight))
	_list.add_child(UIStyle.wrap(UIStyle.label("You cannot travel during a fight." if fight else "Touch an Aetherstone once to travel to it from anywhere.", UIStyle.S_SMALL, UIStyle.BAD if fight else UIStyle.MUTED), 260))
	_list.add_child(UIStyle.spacer())
	for k: Array in [["available", "New quest"], ["ready", "Turn in quest"], ["active", "Quest in progress"]]:
		var h := UIStyle.hbox(10)
		h.add_child(MarkKey.new(k[0]))
		h.add_child(UIStyle.label(k[1], UIStyle.S_SMALL, UIStyle.MUTED))
		_list.add_child(h)


const MAP_TITLES := {"akropolis": "Akropolis", "skylands": "The Hesperid Skylands", "eclipse_palace": "The Eclipse Palace"}


func _stone(s: String, on: bool, fight: bool) -> Control:
	var b := RowButton.new(false, func() -> void:
		if Game.teleport(s):
			close(), Vector2(12, 5))
	b.enabled = on and not fight
	b.row.add_child(Icons.rect("aetherstone", 38))
	(b.row.get_child(0) as Control).modulate = Color.WHITE if on else Color(0.45, 0.42, 0.6)
	b.row.add_child(UIStyle.ellipsis(UIStyle.label(String(Game.STONES[s][1]) if on else "Undiscovered", UIStyle.S_BODY, UIStyle.IVORY if on else UIStyle.FAINT, 700)))
	return b


class MarkKey extends Control:
	var k := ""

	func _init(kind: String) -> void:
		k = kind
		custom_minimum_size = Vector2(28, 30)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		WorldOverlay.draw_marker(self, size * 0.5, k, 0.6)


class MapView extends Control:
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		size_flags_vertical = SIZE_EXPAND_FILL
		clip_contents = true

	func _process(_dt: float) -> void:
		if is_visible_in_tree():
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

	func _label(f: Font, c: Vector2, t: String, fs: int) -> void:
		var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var q := Vector2(clampf(c.x - w * 0.5, 8.0, size.x - w - 8.0), c.y)
		draw_string_outline(f, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 11, UIStyle.INK)
		draw_string(f, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIStyle.PAPER)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), {"skylands": Color("a9d9fb"), "eclipse_palace": Color("2a2050")}.get(Game.map_id, Color("2492c8")))
		var r := _area()
		var side := sideways()
		var pts := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
		if MapBaker.texture:
			draw_colored_polygon(pts, Color.WHITE, PackedVector2Array([Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(0, 0)]) if side else PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]), MapBaker.texture)
		var f := UIStyle.font(700, true)
		if Game.map_id == "akropolis":
			for z: Array in [["Akropolis", 0.0], ["Southern Groves", 270.0], ["Northern Pass", -225.0], ["Unfinished Yard", -400.0]]:
				_label(f, Vector2(to_map(Vector3(0, 0, z[1])).x, r.position.y + (34 if z[1] != -400.0 else 62)), z[0], 24)
		for s: Node3D in get_tree().get_nodes_in_group("aetherstone"):
			var on: bool = s.get_meta("stone_id", "") in Game.stones
			var c2 := to_map(s.global_position)
			Icons.draw(self, "aetherstone", Rect2(c2 - Vector2(18, 18), Vector2(36, 36)), Color.WHITE if on else Color(0.45, 0.45, 0.5))
			draw_rect(Rect2(c2 - Vector2(18, 18), Vector2(36, 36)), UIStyle.INK, false, 5.0)
			draw_rect(Rect2(c2 - Vector2(18, 18), Vector2(36, 36)), UIStyle.PAPER if on else UIStyle.FAINT, false, 2.0)
			if on and Game.map_id != "akropolis":
				_label(f, c2 + Vector2(0, 44), String(Game.STONES.get(s.get_meta("stone_id", ""), ["", ""])[1]), 20)
		var q2 := QuestGuide.current()
		if q2 != "" and Game.quest_state(q2) == "active":
			var g := QuestGuide.goal(q2)
			if not g.is_empty():
				var gp := to_map(g.pos)
				draw_circle(gp, 22, Color("ffcf56", 0.25), true, -1.0, true)
				draw_arc(gp, 22, 0, TAU, 40, Color("ffcf56"), 2.0, true)
		for n: Node3D in get_tree().get_nodes_in_group("npc"):
			var mk: String = Game.npc_marker(n.id)
			if mk != "":
				WorldOverlay.draw_marker(self, to_map(n.global_position), mk, 0.75)
		var pl: Node3D = Game.player
		if is_instance_valid(pl):
			var c3 := to_map(pl.global_position)
			var a := float(pl.get("facing")) if pl.get("facing") != null else 0.0
			var fd := Vector2(cos(a), -sin(a)) if side else Vector2(sin(a), cos(a))
			var fn := fd.orthogonal()
			draw_colored_polygon(PackedVector2Array([c3 + fd * 18, c3 - fd * 12 + fn * 12, c3 - fd * 6, c3 - fd * 12 - fn * 12]), UIStyle.INK)
			draw_colored_polygon(PackedVector2Array([c3 + fd * 13, c3 - fd * 9 + fn * 8, c3 - fd * 4, c3 - fd * 9 - fn * 8]), Color("fff7e2"))
		var nb := Vector2(34, size.y - 34)
		draw_circle(nb, 20, UIStyle.LACQUER, true, -1.0, true)
		draw_arc(nb, 20, 0, TAU, 32, UIStyle.BRONZE, 1.5, true)
		var nd := Vector2(-1, 0) if side else Vector2(0, -1)
		draw_colored_polygon(PackedVector2Array([nb + nd * 33, nb + nd * 20 + nd.orthogonal() * 8, nb + nd * 20 - nd.orthogonal() * 8]), UIStyle.CORAL)
		draw_string(f, nb + Vector2(-7, 7), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.IVORY)
