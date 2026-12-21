class_name MeanderRule
extends Control
## Horizontal Greek-key ornament (or a plain fading hairline when `plain`).

var color := UIStyle.BRONZE
var plain := false
var unit := 14.0
var fade := true


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(20, 14)


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		queue_redraw()


func _draw() -> void:
	var w := size.x
	var cy := size.y * 0.5
	if plain:
		draw_polyline_colors(PackedVector2Array([Vector2(0, cy), Vector2(w, cy)]), PackedColorArray([color, Color(color, 0.0)]), 1.5, true)
		return
	var u := unit
	var n := int(w / u)
	if n < 1:
		return
	var x0 := (w - n * u) * 0.5
	var t := cy - u * 0.5
	var b := cy + u * 0.5
	var pts := PackedVector2Array()
	for i in n:
		var x := x0 + i * u
		# one key: up, over, down, back inside, and out along the base
		pts.append_array([Vector2(x, b), Vector2(x, t), Vector2(x + u * 0.75, t), Vector2(x + u * 0.75, b - u * 0.28),
			Vector2(x + u * 0.36, b - u * 0.28), Vector2(x + u * 0.36, b - u * 0.62)])
		_flush(pts, w)
		pts.clear()
		draw_line(Vector2(x, b), Vector2(x + u, b), _c(x, w), 1.5)


func _flush(pts: PackedVector2Array, w: float) -> void:
	draw_polyline(pts, _c(pts[0].x, w), 1.5)


func _c(x: float, w: float) -> Color:
	if not fade:
		return color
	var k := 1.0 - absf(x / w * 2.0 - 1.0)
	return Color(color, color.a * clampf(k * 3.0, 0.0, 1.0))
