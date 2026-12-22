class_name RoundButton
extends Control
## Small bronze-rimmed seal with an engraved icon. Used for the main menu row, map zoom and window tools.

signal pressed

var icon := ""
var px := 30.0
var on := false:
	set(v):
		if v != on:
			on = v
			queue_redraw()
var off := false:
	set(v):
		off = v
		queue_redraw()
var _hover := false


func _init(i: String, size_px := 30.0, title := "", key := "", desc := "") -> void:
	icon = i
	px = size_px
	custom_minimum_size = Vector2(px, px)
	size = custom_minimum_size
	mouse_filter = MOUSE_FILTER_PASS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_entered.connect(func() -> void:
		_hover = true
		queue_redraw()
		if title != "":
			UITip.show_text(self, title, desc, key))
	mouse_exited.connect(func() -> void: _hover = false; queue_redraw(); UITip.hide_for(self))


func _has_point(p: Vector2) -> bool:
	return p.distance_to(Vector2(px, px) * 0.5) < px * 0.5


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if e.pressed and not off:
			Ui.sfx("ui_click")
			pressed.emit()


func _draw() -> void:
	var g := px * 0.10
	draw_texture_rect(Ui.tex("round_hover" if _hover and not off else ("round_on" if on else "round_btn")), Rect2(-g, -g, px + g * 2, px + g * 2), false, Color(1, 1, 1, 0.45 if off else 1.0))
	var c := Vector2(px, px) * 0.5
	var col := Color("fff0c8") if _hover else Color("d9c9a2")
	if icon in ["plus", "minus"]:
		var k := px * 0.18
		draw_line(c - Vector2(k, 0), c + Vector2(k, 0), col, 1.8, true)
		if icon == "plus":
			draw_line(c - Vector2(0, k), c + Vector2(0, k), col, 1.8, true)
		return
	var s := px * 0.62
	Icons.draw(self, icon, Rect2(c - Vector2(s, s) * 0.5, Vector2(s, s)), Color(col, 0.4 if off else 1.0) if icon.begins_with("glyph_") else Color.WHITE)
