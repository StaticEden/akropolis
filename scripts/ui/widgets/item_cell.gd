class_name ItemCell
extends Control
## Square item cell: bag, doll, shop, rewards. Right or double click = use it, left click = menu.

signal activated(item: Dictionary)
signal clicked(item: Dictionary)

var item: Dictionary = {}
var count := 1
var ghost := "" ## engraved glyph shown when empty
var hint := ""
var dim := false
var better := false
var level := false ## show the item level in the corner
var buying := false
var on := false:
	set(v):
		on = v
		queue_redraw()
var _hover := false


func _init(px := 46.0) -> void:
	custom_minimum_size = Vector2(px, px)
	mouse_filter = MOUSE_FILTER_PASS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_entered.connect(func() -> void:
		_hover = true
		queue_redraw()
		UITip.show_item(self, item, hint, buying))
	mouse_exited.connect(func() -> void:
		_hover = false
		queue_redraw()
		UITip.hide_for(self))


func put(it: Dictionary, n := 1) -> void:
	item = it
	count = n
	if _hover:
		if it.is_empty():
			UITip.hide_for(self)
		else:
			UITip.show_item(self, it, hint, buying)
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		if item.is_empty() and ghost == "":
			return
		accept_event()
		if e.button_index == MOUSE_BUTTON_RIGHT or e.double_click:
			activated.emit(item)
		else:
			clicked.emit(item)


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, custom_minimum_size)
	if item.is_empty():
		Ui.patch(self, "slot_empty", r)
		if ghost != "":
			Icons.draw(self, ghost, r.grow(-r.size.x * 0.24), Color(0.72, 0.74, 0.76, 0.42 if not _hover else 0.7))
		if on:
			Ui.patch(self, "slot_rim", r, Ui.BRONZE_HI)
		return
	var col := UITip.item_color(item)
	var rare := int(item.get("rarity", 0))
	draw_rect(r.grow(-2), Color(0.03, 0.035, 0.04))
	if rare > 0:
		draw_texture_rect(Ui.tex("soft"), r.grow(r.size.x * 0.12), false, Color(col, 0.55))
	Icons.draw(self, String(item.get("icon", "")), r.grow(-1.5), Color(0.55, 0.42, 0.42) if dim else Color.WHITE)
	Ui.patch(self, "slot_hover" if _hover else "slot_over", r)
	if rare > 0:
		Ui.patch(self, "slot_rim", r, Color(col, 0.9))
	if on:
		Ui.patch(self, "slot_rim", r.grow(1.0), Ui.BRONZE_HI)
	if better:
		var c := Vector2(r.size.x - 9, 10)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -7), c + Vector2(7, 4), c + Vector2(-7, 4)]), Color(Ui.INK, 0.9))
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -4.6), c + Vector2(4.6, 2.6), c + Vector2(-4.6, 2.6)]), Ui.GOOD)
	if level and int(item.get("ilvl", 0)) > 0:
		Ui.text(self, Vector2(r.size.x - 3, r.size.y - 3), str(int(item.ilvl)), 13, Ui.IVORY, 600, 1)
	if count > 1:
		Ui.text(self, Vector2(r.size.x - 3, r.size.y - 2), str(count), 15, Ui.IVORY, 600, 1)
