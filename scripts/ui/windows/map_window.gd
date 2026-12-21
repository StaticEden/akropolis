class_name MapWindow
extends GameWindow
## Whole-world map (rotated so north is left, it is a long country) with travel list.

var _view: MapView
var _list: VBoxContainer
const STONES := {"city": ["Akropolis Plaza", "City"], "south": ["Grove Road", "Southern Groves"], "north": ["Lykos' Camp", "Northern Pass"]}


func _init() -> void:
	super("map", "Map", Vector2(1330, 640))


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
	_list.custom_minimum_size.x = 270
	row.add_child(_list)


func refresh() -> void:
	UIStyle.clear(_list)
	_list.add_child(UIStyle.section("Aetherstones"))
	var found: Array = Game.stones
	var pl: Object = Game.player
	var fight: bool = is_instance_valid(pl) and pl.has_method("in_combat") and pl.in_combat()
	var ids := STONES.keys()
	for n in get_tree().get_nodes_in_group("aetherstone"):
		if not n.get_meta("stone_id", "") in ids:
			ids.append(n.get_meta("stone_id"))
	for s in ids:
		var nm: Array = STONES.get(s, [String(s).capitalize(), ""])
		var on: bool = s in found
		var b := RowButton.new(false, func() -> void:
			if Game.teleport(s):
				close())
		b.enabled = on and not fight
		b.row.add_child(Icons.rect("aetherstone", 42))
		(b.row.get_child(0) as Control).modulate = Color.WHITE if on else Color(0.4, 0.4, 0.45)
		var v := UIStyle.vbox(-3)
		v.size_flags_horizontal = SIZE_EXPAND_FILL
		v.add_child(UIStyle.ellipsis(UIStyle.label(nm[0] if on else "Undiscovered", UIStyle.S_BODY, UIStyle.IVORY if on else UIStyle.FAINT, 700)))
		v.add_child(UIStyle.ellipsis(UIStyle.label("Travel here" if on else nm[1], UIStyle.S_SMALL, UIStyle.TEAL if on and not fight else UIStyle.MUTED)))
		b.row.add_child(v)
		_list.add_child(b)
	_list.add_child(UIStyle.wrap(UIStyle.label("You cannot travel during a fight." if fight else "Touch an Aetherstone once to travel to it from anywhere.", UIStyle.S_SMALL, UIStyle.BAD if fight else UIStyle.MUTED), 260))
	_list.add_child(UIStyle.spacer())
	for k: Array in [["available", "New quest"], ["ready", "Turn in quest"], ["active", "Quest in progress"]]:
		var h := UIStyle.hbox(10)
		h.add_child(MarkKey.new(k[0]))
		h.add_child(UIStyle.label(k[1], UIStyle.S_SMALL, UIStyle.MUTED))
		_list.add_child(h)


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

	## north (-Z) points left; east (+X) points up
	func to_map(p: Vector3) -> Vector2:
		var uv := MapBaker.to_uv(p)
		var r := _area()
		return r.position + Vector2(uv.y, 1.0 - uv.x) * r.size

	func _area() -> Rect2:
		var k := minf(size.x / MapBaker.RECT.size.y, size.y / MapBaker.RECT.size.x)
		var s := Vector2(MapBaker.RECT.size.y, MapBaker.RECT.size.x) * k
		return Rect2((size - s) * 0.5, s)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("1d4f66"))
		var r := _area()
		var pts := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
		if MapBaker.texture:
			draw_colored_polygon(pts, Color(0.95, 0.92, 0.88), PackedVector2Array([Vector2(1, 0), Vector2(1, 1), Vector2(0, 1), Vector2(0, 0)]), MapBaker.texture)
		var f := UIStyle.font(700, true)
		for z: Array in [["Akropolis", 0.0, 78.0], ["Southern Groves", 270.0, 110.0], ["Northern Pass", -225.0, 110.0], ["Unfinished Yard", -400.0, 60.0]]:
			var c := to_map(Vector3(0, 0, z[1]))
			var fs := 24
			var lines := String(z[0]).split(" ") if z[1] == -400.0 else PackedStringArray([z[0]])
			for i in lines.size():
				var w := f.get_string_size(lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
				var q := Vector2(c.x - w * 0.5, r.position.y + 34 + i * 26)
				draw_string_outline(f, q, lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 9, Color(UIStyle.INK, 0.8))
				draw_string(f, q, lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIStyle.IVORY)
		for s: Node3D in get_tree().get_nodes_in_group("aetherstone"):
			var on: bool = s.get_meta("stone_id", "") in Game.stones
			var c2 := to_map(s.global_position)
			Icons.draw(self, "aetherstone", Rect2(c2 - Vector2(18, 18), Vector2(36, 36)), Color.WHITE if on else Color(0.45, 0.45, 0.5))
			draw_rect(Rect2(c2 - Vector2(18, 18), Vector2(36, 36)), UIStyle.BRONZE_HI if on else UIStyle.FAINT, false, 1.5)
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
			var fd := Vector2(cos(a), -sin(a)) # +Z right, +X up
			var fn := fd.orthogonal()
			draw_colored_polygon(PackedVector2Array([c3 + fd * 18, c3 - fd * 12 + fn * 12, c3 - fd * 6, c3 - fd * 12 - fn * 12]), UIStyle.INK)
			draw_colored_polygon(PackedVector2Array([c3 + fd * 13, c3 - fd * 9 + fn * 8, c3 - fd * 4, c3 - fd * 9 - fn * 8]), Color("fff7e2"))
		var nb := Vector2(34, size.y - 34)
		draw_circle(nb, 20, UIStyle.LACQUER, true, -1.0, true)
		draw_arc(nb, 20, 0, TAU, 32, UIStyle.BRONZE, 1.5, true)
		draw_colored_polygon(PackedVector2Array([nb + Vector2(-32, 0), nb + Vector2(-20, -7), nb + Vector2(-20, 7)]), Color("ff9a7a"))
		draw_string(f, nb + Vector2(-7, 7), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIStyle.IVORY)
