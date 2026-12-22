class_name PartyList
extends Control
## Up to eight people, you first: class tile, number, level, name, HP and MP as thin lines with their numbers, statuses, casting.
## Left click targets, right click opens a small menu.

const ROW := 41.0
const W := 380.0

var _rows: Array[Row] = []
var _t := 0.0
var _head := ""


func _init() -> void:
	custom_minimum_size = Vector2(W, 20 + ROW * 8)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_IGNORE
	for i in 8:
		var r := Row.new(i)
		r.position = Vector2(0, 22 + i * ROW)
		r.visible = false
		_rows.append(r)
		add_child(r)


func refresh() -> void:
	_t = 0.0


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.12
	var l := Soc.party()
	var h: String = ["", "Solo", "Light Party", "Light Party", "Light Party"][l.size()] if l.size() < 5 else "Full Party"
	if h != _head:
		_head = h
		queue_redraw()
	for i in 8:
		_rows[i].visible = i < l.size()
		if i < l.size():
			_rows[i].put(l[i])


func _draw() -> void:
	Ui.text(self, Vector2(2, 15), _head, 16, Ui.IVORY, 400, -1, true)


class Row extends Control:
	var i := 0
	var m := {}
	var _sig := ""
	var _hover := false
	var _st: StatusIcons
	var _far := false

	func _init(n: int) -> void:
		i = n
		custom_minimum_size = Vector2(PartyList.W, PartyList.ROW)
		size = Vector2(246, PartyList.ROW)
		mouse_filter = MOUSE_FILTER_PASS
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_st = StatusIcons.new(24, 5)
		_st.position = Vector2(250, 1)
		_st.size = Vector2(140, 38)
		add_child(_st)
		mouse_entered.connect(func() -> void: _hover = true; queue_redraw())
		mouse_exited.connect(func() -> void: _hover = false; queue_redraw())

	func _has_point(p: Vector2) -> bool:
		return Rect2(0, 0, 244, PartyList.ROW).has_point(p)

	func unit() -> Object:
		var u: Variant = m.get("node")
		return u if is_instance_valid(u) else null

	func put(d: Dictionary) -> void:
		m = d
		var u := unit()
		_st.unit = u
		var me: Object = Game.player
		_far = u == null or is_instance_valid(me) and u is Node3D and (u as Node3D).global_position.distance_to(me.global_position) > 40.0
		var s := "%s|%s|%s|%s" % [d.get("name", ""), d.get("cls", ""), d.get("level", 0), _far]
		if u:
			var c: Dictionary = u.casting if u.get("casting") is Dictionary else {}
			s += "|%d|%d|%d|%d|%s%d" % [int(_g(u, "hp")), int(_g(u, "max_hp")), int(_g(u, "mp")), int(_g(u, "max_mp")), c.get("name", ""), int(100.0 * float(c.get("t", 0.0)) / maxf(0.01, float(c.get("total", 1.0))))]
			s += "t" if is_instance_valid(me) and me.get("target") == u else ""
		if s != _sig:
			_sig = s
			queue_redraw()

	func _g(u: Object, k: String) -> float:
		var v: Variant = u.get(k)
		return float(v) if v != null else 0.0

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			accept_event()
			var u := unit()
			if e.button_index == MOUSE_BUTTON_LEFT:
				if u:
					Game.set_target(u)
			else:
				CtxMenu.person(m)

	func _draw() -> void:
		var u := unit()
		var a := 0.55 if _far else 1.0
		if _hover:
			draw_texture_rect(Ui.tex("fade"), Rect2(-4, 1, 250, PartyList.ROW - 3), false, Color(Ui.BRONZE, 0.30))
		var cls := String(m.get("cls", ""))
		var ic := Rect2(2, 4, 28, 28)
		draw_rect(ic, Color(Ui.ROLE.get(cls, Ui.SLATE_HI), a))
		Icons.draw(self, "emblem_" + cls if Icons.has("emblem_" + cls) else "class_" + cls, ic.grow(-1), Color(1, 1, 1, a))
		Ui.patch(self, "slot_over", ic, Color(1, 1, 1, a))
		draw_rect(Rect2(36, 7, 13, 13), Color(Ui.INK, 0.8 * a))
		draw_rect(Rect2(37, 8, 11, 11), Color(Ui.BRONZE_HI if i == 0 else Color("d6d9d8"), a))
		Ui.text(self, Vector2(42.5, 18), str(i + 1), 12, Color("1a1714", a), 700, 0, false, 0.0)
		var x := 53.0 + Ui.text(self, Vector2(53, 19), "Lv%d" % int(m.get("level", 1)), 13, Color(Ui.IVORY, a), 500)
		var col := Color(Ui.PARTY_CYAN if i > 0 else Ui.IVORY, a)
		var c: Dictionary = u.casting if u and u.get("casting") is Dictionary else {}
		if c.is_empty():
			Ui.text(self, Vector2(x + 6, 19), String(m.get("name", "")), 16, col, 500, -1, false, 1.0, 240 - x)
		else:
			Ui.text(self, Vector2(x + 6, 17), String(c.get("name", "")), 14, Color(Ui.CAST, a), 500, -1, false, 1.0, 240 - x)
			Ui.bar(self, Rect2(x + 6, 19, 234 - x, 2), clampf(float(c.get("t", 0.0)) / maxf(0.01, float(c.get("total", 1.0))), 0, 1), Ui.CAST)
		if u == null or u.get("max_hp") == null:
			Ui.rule(self, Vector2(140, 26), 104, Color(Ui.PLAYER_BLUE, 0.6))
			return
		var f := clampf(_g(u, "hp") / maxf(_g(u, "max_hp"), 1.0), 0.0, 1.0)
		var hc := Ui.PALE_HP if f > 0.5 else (Color("f0cf7c") if f > 0.25 else Ui.HP_LOW)
		Ui.bar(self, Rect2(37, 24, 98, 4), f, hc, 0.0, a)
		Ui.bar(self, Rect2(145, 24, 96, 4), clampf(_g(u, "mp") / maxf(_g(u, "max_mp"), 1.0), 0, 1), Color("d9c3dc"), 0.0, a)
		Ui.text(self, Vector2(136, 40), str(ceili(_g(u, "hp"))), 16, Color(hc if f <= 0.5 else Ui.IVORY, a), 400, 1, true)
		Ui.text(self, Vector2(242, 40), str(int(_g(u, "mp"))), 16, Color(Ui.IVORY, a), 400, 1, true)
