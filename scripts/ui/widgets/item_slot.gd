class_name ItemSlot
extends Control
## Square item cell used by bag, paperdoll and shop.

signal activated(item: Dictionary) ## right click or double click
signal clicked(item: Dictionary)

var item: Dictionary = {}
var count := 1
var ghost := "" ## silhouette shown when empty
var hint := ""
var dim := false
var better := false
var buying := false

var _hover := false


func _init(px := 66.0) -> void:
	custom_minimum_size = Vector2(px, px)
	mouse_filter = MOUSE_FILTER_STOP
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
	if e is InputEventMouseButton and e.pressed and not item.is_empty():
		if e.button_index == MOUSE_BUTTON_RIGHT or (e.button_index == MOUSE_BUTTON_LEFT and e.double_click):
			accept_event()
			activated.emit(item)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			accept_event()
			clicked.emit(item)


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, Color(UIStyle.WELL, 0.9))
	if item.is_empty():
		if ghost != "":
			Icons.draw(self, ghost, r.grow(-size.x * 0.16), Color(1, 1, 1, 0.8))
		draw_rect(r.grow(-0.75), Color(UIStyle.BRONZE_LO, 0.8 if ghost != "" else 0.45), false, 1.5)
		return
	var col := UITip.item_color(item)
	var rar := int(item.get("rarity", 0))
	Icons.draw(self, String(item.get("icon", "")), r.grow(-3), Color(0.5, 0.46, 0.5) if dim else Color.WHITE)
	if rar > 0: # rarity wash rising from the bottom edge
		var g := r.grow(-3)
		var h := g.size.y * 0.42
		draw_polygon(PackedVector2Array([Vector2(g.position.x, g.end.y - h), Vector2(g.end.x, g.end.y - h), g.end, Vector2(g.position.x, g.end.y)]),
			PackedColorArray([Color(col, 0), Color(col, 0), Color(col, 0.42), Color(col, 0.42)]))
	draw_rect(r.grow(-1.25), col if rar > 0 else UIStyle.BRONZE, false, 2.5 if rar > 0 else 1.5)
	if _hover:
		draw_rect(r.grow(-1.25), UIStyle.IVORY, false, 2.5)
		draw_rect(r.grow(-3), Color(1, 1, 1, 0.08))
	if better:
		var c := Vector2(size.x - 13, 14)
		var tri := PackedVector2Array([c + Vector2(0, -9), c + Vector2(9, 5), c + Vector2(-9, 5)])
		draw_colored_polygon(tri, UIStyle.INK)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -5.5), c + Vector2(5.5, 3), c + Vector2(-5.5, 3)]), UIStyle.GOOD)
	if count > 1:
		var f := UIStyle.font(800)
		var s := str(count)
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
		draw_string_outline(f, Vector2(size.x - w - 7, size.y - 7), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, 7, UIStyle.INK)
		draw_string(f, Vector2(size.x - w - 7, size.y - 7), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, UIStyle.IVORY)
