class_name ThinBar
extends Control
## Thin progress bar with optional text over it, left and right.

var _f := 0.0
var _col := Ui.XP
var _l := ""
var _r := ""


func _init(col := Ui.XP, w := 0.0) -> void:
	_col = col
	custom_minimum_size = Vector2(w, 24)
	size_flags_horizontal = SIZE_EXPAND_FILL
	mouse_filter = MOUSE_FILTER_IGNORE


func put(f: float, left := "", right := "") -> void:
	_f = clampf(f, 0.0, 1.0)
	_l = left
	_r = right
	custom_minimum_size.y = 24 if left != "" or right != "" else 9
	queue_redraw()


func _draw() -> void:
	var y := size.y - 6.0
	Ui.text(self, Vector2(1, y - 4), _l, 14, Ui.MUTED, 400, -1, false, 0.0)
	Ui.text(self, Vector2(size.x - 1, y - 4), _r, 14, Ui.IVORY, 500, 1, false, 0.0)
	Ui.bar(self, Rect2(1, y, size.x - 2, 4), _f, _col)
