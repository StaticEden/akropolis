class_name CosCard
extends Control
## Collectible card for one cosmetic: rarity frame, icon, name, state (worn, owned, price, where to get it).

const SZ := Vector2(138, 172)

var id := ""
var d := {}
var sel := false
var _owned := false
var _worn := false
var _h := false
var _cb: Callable
var _cb2: Callable


func _init(cos_id: String, data: Dictionary, owned: bool, worn: bool, selected: bool, cb: Callable, cb2 := Callable()) -> void:
	id = cos_id
	d = data
	sel = selected
	_owned = owned
	_worn = worn
	_cb = cb
	_cb2 = cb2
	custom_minimum_size = SZ
	mouse_filter = MOUSE_FILTER_PASS # wheel must reach the scroll container
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_entered.connect(func() -> void: _h = true; UIStyle.sfx("ui_hover"); queue_redraw())
	mouse_exited.connect(func() -> void: _h = false; queue_redraw())


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		UIStyle.sfx("ui_click")
		if e.double_click and _cb2.is_valid():
			_cb2.call_deferred(id)
		else:
			_cb.call_deferred(id)


static func rarity(r: int) -> Color:
	return UIStyle.RARITY.values()[clampi(r, 0, 3)]


func _draw() -> void:
	var col := rarity(int(d.get("rarity", 0)))
	var o := -3.0 if _h or sel else 0.0
	var r := Rect2(3, 3 + o, SZ.x - 6, SZ.y - 6)
	var bx := LacquerBox.new()
	bx.diagonal = true
	bx.cut = 18.0
	var p := bx.shape(r)
	draw_polyline(LacquerBox.closed(p), UIStyle.INK, 8.0, true)
	draw_polygon(p, PackedColorArray([col.darkened(0.42), col.darkened(0.42), col.darkened(0.42), Color("1b1540"), Color("1b1540"), Color("1b1540")]))
	# light fan behind the icon, more rays for rarer things
	var c := Vector2(SZ.x * 0.5, 58 + o)
	for i in 6 + int(d.get("rarity", 0)) * 3:
		var a := TAU * i / (6 + int(d.get("rarity", 0)) * 3)
		draw_colored_polygon(PackedVector2Array([c, c + Vector2.from_angle(a - 0.1) * 48, c + Vector2.from_angle(a + 0.1) * 48]), Color(1, 1, 1, 0.10))
	var ir := Rect2(c - Vector2(43, 43), Vector2(86, 86))
	Icons.draw(self, String(d.get("icon", "")), ir, Color.WHITE if _owned or _cb2.is_valid() else Color(0.62, 0.58, 0.78))
	draw_rect(ir, UIStyle.INK, false, 5.0)
	draw_rect(ir, col, false, 2.5)
	# name, two lines at most
	var f := UIStyle.font(700)
	var ls := _wrap2(f, String(d.get("name", id)), 15, SZ.x - 22)
	for i in ls.size():
		HudParts.text_c(self, f, Vector2(SZ.x * 0.5, 120 + o + i * 17 + (8 if ls.size() == 1 else 0)), ls[i], 15, UIStyle.PAPER if _owned else Color("cfc6ea"), 5)
	var y := 161.0 + o
	if _worn:
		draw_colored_polygon(LacquerBox.slab(Rect2(22, y - 16, SZ.x - 44, 20), 7), UIStyle.CORAL)
		HudParts.text_c(self, UIStyle.font(700, true), Vector2(SZ.x * 0.5, y), "Worn", 15, UIStyle.PAPER, 0)
	elif not WardrobeWindow.in_stock(d):
		HudParts.text_c(self, f, Vector2(SZ.x * 0.5, y), "Soon", 14, UIStyle.MUTED, 5)
	elif _owned:
		HudParts.text_c(self, f, Vector2(SZ.x * 0.5, y), "Owned", 14, UIStyle.GOOD, 5)
	elif String(d.get("currency", "none")) != "none":
		var s := UIStyle.num(d.price)
		var g := UIStyle.font(800)
		var w := g.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x
		var x := (SZ.x - w - 24) * 0.5
		Icons.draw(self, String(d.currency), Rect2(x, y - 16, 20, 20))
		var purse := int(Game.char.get(String(d.currency), 0))
		draw_string_outline(g, Vector2(x + 24, y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 6, UIStyle.INK)
		draw_string(g, Vector2(x + 24, y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, (UIStyle.GOLD if d.currency == "gold" else UIStyle.STARDUST) if purse >= int(d.price) else UIStyle.BAD)
	else:
		_padlock(Vector2(SZ.x * 0.5, y - 6))
	draw_polyline(LacquerBox.closed(p), UIStyle.PAPER if sel else (UIStyle.BRONZE_HI if _h else col), 4.5 if sel else 2.5, true)


func _padlock(c: Vector2) -> void:
	draw_arc(c + Vector2(0, -3), 6, PI, TAU, 14, UIStyle.INK, 6.0, true)
	draw_arc(c + Vector2(0, -3), 6, PI, TAU, 14, UIStyle.MUTED, 3.0, true)
	draw_rect(Rect2(c + Vector2(-9, -3), Vector2(18, 13)), UIStyle.INK)
	draw_rect(Rect2(c + Vector2(-7, -1), Vector2(14, 9)), UIStyle.MUTED)


static func _wrap2(f: Font, s: String, fs: int, w: float, most := 2) -> Array:
	var out := [""]
	for word in s.split(" "):
		var t: String = word if out[-1] == "" else out[-1] + " " + word
		if f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w and out[-1] != "":
			out.append(word)
		else:
			out[-1] = t
	if out.size() > most:
		out = out.slice(0, most - 1) + [" ".join(PackedStringArray(out.slice(most - 1)))]
		while out[-1].length() > 2 and f.get_string_size(out[-1], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w:
			out[-1] = out[-1].left(-2) + "…"
	return out
